"""Search a temporary project, home and library, never the real ones."""

import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("find_guidance", Path(__file__).with_name("find_guidance.py"))
guidance = importlib.util.module_from_spec(SPEC)
sys.dont_write_bytecode = True
SPEC.loader.exec_module(guidance)

SKILL = "---\nname: {0}\ndescription: {1}\n---\n\n# {0}\n\n{2}\n"


class FindGuidanceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.repo, self.home, self.library = (self.root / name for name in ("repo", "home", "library"))
        for path in (self.repo, self.home, self.library):
            path.mkdir()
        subprocess.run(["git", "init", "--quiet", str(self.repo)], check=True)

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def search(self, *ideas):
        out = io.StringIO()
        argv = ["find_guidance.py", str(self.repo), *ideas, "--library", str(self.library)]
        with patch.object(sys, "argv", argv), patch.object(Path, "home", return_value=self.home), redirect_stdout(out):
            guidance.main()
        return out.getvalue()

    def test_ranks_the_owner_above_a_file_that_mentions_the_idea(self):
        self.write(self.repo / ".gitignore", ".claude/\n")
        self.write(self.repo / ".claude/rules/copy.md", "# Copy\n\nNever mention a rollback to a customer. " + "Be brief. " * 300)
        self.write(self.repo / ".claude/rules/writes.md", "# Writes share one transaction\n\nA rollback erases both.\n")
        out = self.search("transaction", "rollback")
        self.assertIn("rule: 2 of 2 match", out)
        self.assertIn("2/2 ideas, 1 in title  .claude/rules/writes.md", out)
        self.assertLess(out.index("rules/writes.md"), out.index("rules/copy.md"))

    def test_lists_a_skill_once_when_the_project_links_or_repeats_it(self):
        text = SKILL.format("commit-audit", "Check the commit order", "Read each commit.")
        self.write(self.repo / ".agents/skills/commit-audit/SKILL.md", text)
        (self.repo / ".claude/skills").mkdir(parents=True)
        (self.repo / ".claude/skills/commit-audit").symlink_to("../../.agents/skills/commit-audit")
        self.write(self.home / ".claude/skills/commit-audit/SKILL.md", text)
        out = self.search("commit")
        self.assertIn("## project: 1 files", out)
        self.assertIn("## user: 1 files, 1 left out because a source above has them", out)
        self.assertEqual(out.count("commit-audit/SKILL.md"), 1)

    def test_counts_the_copies_that_only_the_user_has(self):
        text = SKILL.format("commit-audit", "Check the commit order", "Read each commit.")
        self.write(self.home / ".claude/skills/commit-audit/SKILL.md", text)
        self.write(self.home / ".codex/skills/commit-audit/SKILL.md", text)
        self.assertIn(".claude/skills/commit-audit/SKILL.md (+1 copies)", self.search("commit"))

    def test_compares_library_skills_with_the_installed_ones(self):
        same = SKILL.format("same", "Check the commit", "Text.")
        self.write(self.repo / ".claude/skills/same/SKILL.md", same)
        self.write(self.library / "skills/general/same/SKILL.md", same)
        self.write(self.repo / ".claude/skills/old/SKILL.md", SKILL.format("old", "Check the commit", "Old."))
        self.write(self.library / "skills/general/old/SKILL.md", SKILL.format("old", "Check the commit", "New."))
        self.write(self.library / "skills/general/new/SKILL.md", SKILL.format("new", "Check a release", "Text."))
        self.write(self.library / "skills/general/new/references/order.md", "# Commit order\n")
        out = self.search("commit")
        self.assertIn("general/same/SKILL.md [same text in .claude/skills/same/SKILL.md]", out)
        self.assertIn("general/old/SKILL.md [other text in .claude/skills/old/SKILL.md]", out)
        self.assertIn("general/new/references/order.md [not installed]", out)

    def test_an_installed_skill_that_lacks_a_library_file_is_still_installed(self):
        self.write(self.repo / ".claude/skills/pack/SKILL.md", SKILL.format("pack", "Rules by subject", "Text."))
        self.write(self.library / "skills/pack/SKILL.md", SKILL.format("pack", "Rules by subject", "Text."))
        self.write(self.library / "skills/pack/references/order.md", "# Commit order\n")
        self.assertIn("references/order.md [installed without this file: .claude/skills/pack/SKILL.md]", self.search("commit"))

    def test_points_to_the_project_rule_with_the_same_name(self):
        self.write(self.repo / ".claude/rules/order.md", "# Commit order\n")
        self.write(self.library / "skills/rules-pack/SKILL.md", SKILL.format("rules-pack", "Rules by subject", "Text."))
        self.write(self.library / "skills/rules-pack/references/order.md", "# Commit order\n")
        self.assertIn("references/order.md [not installed] [same name as .claude/rules/order.md]", self.search("commit"))

    def test_a_rare_idea_outranks_a_common_one(self):
        for number in range(12):
            self.write(self.repo / f".claude/rules/client_{number}.md", "# Provider calls\n\nEach provider has a timeout.\n")
        self.write(self.repo / ".claude/rules/writes.md", "# Writes\n\nA rollback erases the row.\n")
        out = self.search("provider", "rollback")
        self.assertLess(out.index("rules/writes.md"), out.index("rules/client_"))

    def test_shows_the_best_file_of_a_skill_and_the_paths_of_a_rule(self):
        self.write(self.repo / ".claude/skills/pack/SKILL.md", SKILL.format("pack", "Rules by subject", "One commit."))
        self.write(self.repo / ".claude/skills/pack/references/order.md", "# Commit order\n\nOne commit.\n")
        self.write(self.repo / ".claude/rules/writes.md", '---\npaths:\n  - "lib/**/*.ex"\n  - "app/{jobs,mail}/*"\n---\n\n# Commit once\n')
        out = self.search("commit")
        self.assertIn("skill: 1 of 1 match\n  1/1 ideas, 1 in title  .claude/skills/pack/references/order.md", out)
        self.assertIn("paths: lib/**/*.ex", out)

    def test_reads_only_the_enabled_plugins(self):
        plugins = {}
        for name in ("on@market", "off@market"):
            path = self.root / name
            self.write(path / "skills/audit/SKILL.md", SKILL.format("audit", f"Commit {name}", "Text."))
            plugins[name] = [{"installPath": str(path)}]
        self.write(self.home / ".claude/plugins/installed_plugins.json", json.dumps({"plugins": plugins}))
        self.write(self.home / ".claude/settings.json", json.dumps({"enabledPlugins": {"on@market": True, "off@market": True}}))
        self.write(self.repo / ".claude/settings.json", json.dumps({"enabledPlugins": {"off@market": False}}))
        out = self.search("commit")
        self.assertIn("Commit on@market", out)
        self.assertNotIn("Commit off@market", out)

    def test_keeps_the_best_file_of_each_kind(self):
        for number in range(12):
            self.write(self.repo / f"test/architecture/commit_{number}_test.py", "# commit order\n")
        self.write(self.repo / ".claude/rules/writes.md", "# Writes\n\nBroadcast after the commit.\n")
        out = self.search("commit")
        self.assertIn("rule: 1 of 1 match\n  1/1 ideas, 0 in title  .claude/rules/writes.md", out)
        self.assertIn("check: 12 of 12 match", out)
        self.assertEqual(out.count("test/architecture/commit_"), 10)

    def test_sees_the_check_scripts_and_the_mix_tasks_that_audit(self):
        self.write(self.repo / "bin/check-commit-names", "#!/bin/sh\n# Refuses a commit with a personal name\n")
        self.write(self.repo / "bin/setup", "#!/bin/sh\n# Runs before the first commit\n")
        self.write(self.repo / "lib/mix/tasks/writes.audit.ex", "defmodule Mix.Tasks.Writes.Audit do # one commit per step\n")
        out = self.search("commit")
        self.assertIn("check: 2 of 2 match", out)
        self.assertNotIn("bin/setup", out)

    def test_an_empty_result_still_says_what_it_searched(self):
        self.write(self.repo / ".githooks/pre-commit", "# imports\n")
        out = self.search("payroll")
        self.assertIn("check: 0 of 1 match", out)
        self.assertIn("files searched: project 1, user 0, plugins 0, library library 0", out)


if __name__ == "__main__":
    unittest.main()
