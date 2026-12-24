"""Exercise launch boundaries without starting a model or editing the repository."""

import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("launch", Path(__file__).with_name("launch.py"))
launch = importlib.util.module_from_spec(SPEC)
sys.dont_write_bytecode = True
SPEC.loader.exec_module(launch)


class EngineeringCatalogTest(unittest.TestCase):
    def test_group_plans_match_documented_skills_and_their_entrypoints(self):
        catalog = json.loads((launch.SKILL / "references/audits.json").read_text())
        skills = launch.SKILL.parent.parent
        readme = (skills.parent / "README.md").read_text()
        for group, audits in catalog.items():
            with self.subTest(group=group):
                args = launch.parser().parse_args(["--skills", group])
                plan = launch.build_plan(args, catalog)
                self.assertEqual(plan["not_installed"], [])
                self.assertCountEqual([item["name"] for item in plan["skills"]], audits.keys())
                for item in plan["skills"]:
                    name = item["name"]
                    entry = skills / group / name / "SKILL.md"
                    self.assertEqual(Path(item["path"]), entry)
                    header = entry.read_text().split("---", 2)[1].splitlines()
                    self.assertIn(f"name: {name}", header)
                    self.assertEqual(readme.count(f"](skills/{group}/{name}/SKILL.md)"), 1)

    def test_cross_group_selection_keeps_distinct_specialists_once(self):
        catalog = json.loads((launch.SKILL / "references/audits.json").read_text())
        names = ["test-audit", "test-isolation-audit", "ecto-sandbox-audit", "oban-worker-audit"]
        args = launch.parser().parse_args(["--skills", ",".join(names + ["test-audit"])])
        plan = launch.build_plan(args, catalog)
        self.assertEqual([item["name"] for item in plan["skills"]], names)
        self.assertEqual(plan["mode"], "audit-only")

    def test_every_audit_in_the_plugin_is_in_the_catalog_and_resolves(self):
        catalog = json.loads((launch.SKILL / "references/audits.json").read_text())
        shipped = set()
        for group, audits in catalog.items():
            folder = launch.SKILL.parent.parent / group
            names = {path.parent.name for path in folder.glob("*-audit/SKILL.md")}
            self.assertEqual(names, audits.keys())
            self.assertTrue(shipped.isdisjoint(names))
            shipped |= names
        plan = launch.build_plan(launch.parser().parse_args([]), catalog)
        self.assertEqual(plan["mode"], "audit-only")
        self.assertLessEqual(shipped, {skill["name"] for skill in plan["skills"]})

    def test_general_selection_includes_cross_language_reviews_without_elixir(self):
        catalog = json.loads((launch.SKILL / "references/audits.json").read_text())
        args = launch.parser().parse_args(["--skills", "general"])
        plan = launch.build_plan(args, catalog)
        selected = {skill["name"] for skill in plan["skills"]}
        self.assertEqual(plan["not_installed"], [])
        self.assertTrue({"solid-audit", "duplication-audit", "magic-literal-audit"} <= selected)
        self.assertTrue(selected.isdisjoint({"ecto-types-audit", "liveview-runtime-audit", "oban-runtime-audit"}))


class LaunchTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / ".agents/skills/audit-tree"
        (self.skill / "references").mkdir(parents=True)
        (self.skill / "references/audits.json").write_text(json.dumps({"general": {"sample-audit": "Sample"}, "elixir": {"absent-audit": "Absent"}}))
        sample = self.root / ".agents/skills/sample-audit"
        sample.mkdir()
        (sample / "SKILL.md").write_text("Sample audit")
        subprocess.run(["git", "init", "-b", "feature", str(self.root)], check=True, capture_output=True)
        self.fake = self.root / "codex"
        self.fake.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, pathlib, sys\n"
            "if sys.argv[1:] == ['debug', 'models']:\n"
            " print(pathlib.Path(os.environ['AUDIT_TEST_MODELS']).read_text())\n"
            "else:\n"
            " pathlib.Path(os.environ['AUDIT_TEST_CAPTURE']).write_text(json.dumps(sys.argv[1:]))\n"
            " sys.exit(int(os.environ.get('AUDIT_TEST_EXIT', '0')))\n"
        )
        self.fake.chmod(0o755)
        self.models = self.root / "models.json"
        self.models.write_text(json.dumps({"models": [
            {"slug": name, "supported_reasoning_levels": [{"effort": "high"}],
             "service_tiers": [{"id": "priority"}]}
            for name in ["gpt-6-astra", "gpt-6-sol", "custom-model"]
        ]}))
        self.capture = self.root / "called.json"
        self.root_patch = patch.object(launch, "ROOT", self.root)
        self.skill_patch = patch.object(launch, "SKILL", self.skill)
        self.env_patch = patch.dict(os.environ, {
            "PATH": str(self.root) + os.pathsep + os.environ["PATH"],
            "AUDIT_TEST_MODELS": str(self.models), "AUDIT_TEST_CAPTURE": str(self.capture),
        })
        for item in [self.root_patch, self.skill_patch, self.env_patch]:
            item.start()
            self.addCleanup(item.stop)

    def run_cli(self, *args):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = launch.main(list(args))
        return code, output.getvalue()

    def test_a_group_selects_its_skills_and_a_named_skill_must_be_installed(self):
        code, output = self.run_cli("--skills", "general", "--dry-run")
        self.assertEqual(code, 0)
        plan = json.loads(output)["plan"]
        self.assertEqual([skill["name"] for skill in plan["skills"]], ["sample-audit"])
        self.assertEqual(plan["not_installed"], [])
        with self.assertRaises(SystemExit):
            self.run_cli("--skills", "general,absent-audit", "--dry-run")

    def test_dry_run_starts_no_session_and_writes_no_artifacts(self):
        code, output = self.run_cli("--apply", "--fast", "--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)["plan"]["models"]["implementer"], "gpt-6-sol")
        self.assertFalse(self.capture.exists())
        self.assertFalse((self.root / ".context").exists())

    def test_apply_passes_real_model_and_fast_config_without_shell_expansion(self):
        scope = "$(touch should-not-exist); accounts"
        code, _ = self.run_cli("--apply", "--fast", "--scope", scope,
                               "--coordinator-model", "custom-model", "--max-agents", "2")
        self.assertEqual(code, 0)
        args = json.loads(self.capture.read_text())
        self.assertEqual(args[args.index("--model") + 1], "custom-model")
        self.assertIn('service_tier="fast"', args)
        self.assertIn("agents.max_concurrent_threads_per_session=2", args)
        manifest = json.loads(next((self.root / ".context").rglob("manifest.json")).read_text())
        self.assertEqual(manifest["scope"], scope)
        self.assertEqual(manifest["max_implementers"], 1)
        self.assertEqual(manifest["branch"], "feature")
        self.assertFalse((self.root / "should-not-exist").exists())

    def test_audit_only_is_default_and_inherits_speed(self):
        self.run_cli()
        args = json.loads(self.capture.read_text())
        self.assertFalse(any(arg.startswith("service_tier=") for arg in args))
        manifest = json.loads(next((self.root / ".context").rglob("manifest.json")).read_text())
        self.assertEqual(manifest["mode"], "audit-only")
        self.assertEqual(manifest["max_implementers"], 0)

    def test_missing_skill_is_reported_in_the_full_set_and_refused_by_name(self):
        (self.skill / "references/audits.json").write_text(
            json.dumps({"general": {"sample-audit": "Sample", "absent-audit": "Absent"}}))
        _, output = self.run_cli("--dry-run")
        plan = json.loads(output)["plan"]
        self.assertEqual([skill["name"] for skill in plan["skills"]], ["sample-audit"])
        self.assertEqual(plan["not_installed"], ["absent-audit"])
        with self.assertRaises(SystemExit):
            self.run_cli("--skills", "absent-audit")

    def test_run_artifacts_do_not_appear_in_git_status(self):
        self.run_cli()
        status = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=self.root,
                                check=True, capture_output=True, text=True).stdout
        self.assertNotIn(".context", status)

    def test_unknown_skill_and_unavailable_model_fail_before_launch(self):
        for args in [("--skills", "missing"), ("--auditor-model", "missing")]:
            with self.subTest(args=args), self.assertRaises(SystemExit) as raised:
                self.run_cli(*args)
            self.assertEqual(raised.exception.code, 2)
            self.assertFalse(self.capture.exists())

    def test_unsupported_fast_and_effort_are_not_silently_substituted(self):
        data = json.loads(self.models.read_text())
        data["models"][1]["service_tiers"] = []
        self.models.write_text(json.dumps(data))
        for args in [("--apply", "--fast"), ("--reasoning", "unknown")]:
            with self.subTest(args=args), self.assertRaises(SystemExit):
                self.run_cli(*args)
            self.assertFalse(self.capture.exists())

    def test_apply_refuses_main_and_insufficient_child_slots(self):
        with self.assertRaises(SystemExit):
            self.run_cli("--apply", "--max-agents", "1")
        subprocess.run(["git", "symbolic-ref", "HEAD", "refs/heads/main"], cwd=self.root, check=True)
        with self.assertRaises(SystemExit):
            self.run_cli("--apply")
        self.assertFalse(self.capture.exists())
        self.assertFalse((self.root / ".context").exists())

    def test_preserves_concurrent_file_and_propagates_runtime_failure(self):
        other = self.root / "concurrent.txt"
        other.write_text("other session's work")
        with patch.dict(os.environ, {"AUDIT_TEST_EXIT": "7"}):
            code, _ = self.run_cli("--apply")
        self.assertEqual(code, 7)
        self.assertEqual(other.read_text(), "other session's work")
        initial = next((self.root / ".context").rglob("initial-status.txt")).read_text()
        self.assertIn("concurrent.txt", initial)


if __name__ == "__main__":
    unittest.main()
