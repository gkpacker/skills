"""Exercise ablation selection and grading without running a model or Mix."""

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("ablation", Path(__file__).with_name("ablation.py"))
ablation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ablation)


class AblationTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.report = self.root / "_build/test/junit-report.xml"
        self.report.parent.mkdir(parents=True)
        self.task = {"id": "one", "probe_files": ["test/a_test.exs"],
                     "probe_tests": ["first", "second"], "regress": ["test/b_test.exs"]}
        self.source = self.root / self.task["probe_files"][0]
        self.source.parent.mkdir()
        self.source.write_text('  test "first" do\n  end\n  test "second", ctx do\n  end\n')
        self.targets = ablation.probe_targets(self.task, self.root)

    def test_example_tasks_load_and_their_titles_resolve(self):
        tasks = ablation.load_tasks(Path(ablation.SKILL, "references/example-tasks.json"))
        for task in tasks.values():
            self.assertTrue(Path(task["prompt"]).is_file())
            # The examples are invented, so write the probe files they describe.
            for i, path in enumerate(task["probe_files"]):
                titles = task["probe_tests"] if i == 0 else []
                Path(self.root, path).parent.mkdir(parents=True, exist_ok=True)
                Path(self.root, path).write_text("".join(f'  test "{n}" do\n  end\n' for n in titles))
            groups = ablation.probe_targets(task, self.root)
            self.assertCountEqual([name for group in groups.values() for name in group.values()],
                                  task["probe_tests"])

    def test_refuses_empty_duplicate_or_broad_selections(self):
        path = self.root / "tasks.json"
        for key, value in [("probe_tests", []), ("probe_tests", ["first", "first"]),
                           ("probe_files", []), ("regress", []), ("regress", ["test/"])]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                path.write_text(json.dumps([{**self.task, key: value}]))
                ablation.load_tasks(path)

    def test_prefixes_comments_and_ambiguous_declarations_are_not_targets(self):
        for source in ['test "first extra" do', '# test "first" do',
                       'test "first" do\nend\ntest "first" do']:
            with self.subTest(source=source), self.assertRaises(ValueError):
                self.source.write_text(source + '\nend\ntest "second" do\nend\n')
                ablation.probe_targets(self.task, self.root)

    def grade(self, cases, status):
        def fake_mix(run, args, log):
            self.assertEqual(args, ["test", "test/a_test.exs:1:3", "--seed", "0"])
            self.assertFalse(self.report.exists())
            self.report.write_text(f'<testsuites><testsuite>{cases}</testsuite></testsuites>')
            return status, "100 tests, 0 failures"

        with patch.object(ablation, "mix", side_effect=fake_mix):
            return ablation.grade_probes(self.root, self.targets, self.root)

    first = '<testcase file="test/a_test.exs:1" name="test describe first"/>'
    second = '<testcase file="test/a_test.exs:3" name="test second">{}</testcase>'

    def test_exact_cases_count_and_assertion_failures_earn_only_partial_credit(self):
        excluded = '<testcase file="test/a_test.exs:8" name="test extra"><skipped/></testcase>'
        self.assertEqual(self.grade(self.first + self.second.format("") + excluded, 0), 2)
        self.assertEqual(self.grade(self.first + self.second.format("<failure/>"), 2), 1)

    def test_rejects_skipped_invalid_unrelated_or_duplicate_probes_and_wrong_status(self):
        both = self.first + self.second.format("")
        for cases, status in [(self.first, 0), (both + self.first, 0), (both, 1), (both, 2),
                              (both.replace("test second", "test other"), 0),
                              (both.replace(":3", ":4"), 0),
                              (self.first + self.second.format("<skipped/>"), 0),
                              (self.first + self.second.format("<error/>"), 2),
                              (self.first + self.second.format("<failure/>"), 0)]:
            with self.subTest(cases=cases, status=status), self.assertRaises((ValueError, RuntimeError)):
                self.grade(cases, status)

    def test_stale_report_and_successful_stdout_cannot_grade_a_run(self):
        self.report.write_text(f"<testsuite>{self.first}{self.second.format('')}</testsuite>")
        with patch.object(ablation, "mix", return_value=(0, "Result: 2/2 passed")):
            with self.assertRaisesRegex(RuntimeError, "No JUnit"):
                ablation.grade_probes(self.root, self.targets, self.root)

    def test_provider_credentials_and_worktree_identity_are_not_inherited(self):
        with patch.dict(os.environ, {"PATH": "/bin", "DATABASE_URL": "production",
                                     "MIX_ENV": "prod", "PAYMENTS_CLIENT_SECRET": "private",
                                     "MIX_TEST_PARTITION": "caller"}, clear=True):
            self.assertEqual(ablation.experiment_env(), {"PATH": "/bin", "MIX_ENV": "test"})


if __name__ == "__main__":
    unittest.main()
