import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from coupling import analyze, group  # noqa: E402

HISTORY = [
    ("c1", "one", ["lib/a/x.ex", "lib/b/y.ex"]),
    ("c2", "two", ["lib/a/x.ex", "lib/b/y.ex"]),
    ("c3", "three", ["lib/a/x.ex", "lib/a/z.ex"]),
    ("bulk", "rename all", [f"lib/a/{n}.ex" for n in range(9)]),
]


class CouplingTest(unittest.TestCase):
    def run_analysis(self, exists=lambda name: True, **options):
        return analyze(HISTORY, exists, max_files=5, min_shared=2, **options)

    def test_degree_uses_the_less_changed_file_and_bulk_commits_are_counted_apart(self):
        result = self.run_analysis()
        self.assertEqual((result["commits"], result["skipped_bulk"]), (3, 1))
        self.assertEqual(result["skipped"], [{"commit": "bulk", "files": 9, "subject": "rename all"}])
        self.assertEqual(result["pairs"], [{
            "a": "lib/a/x.ex", "b": "lib/b/y.ex", "shared": 2, "degree": 1.0, "commits": ["c1", "c2"],
        }])

    def test_depth_groups_directories_and_ignores_changes_inside_one(self):
        result = self.run_analysis(depth=2)
        self.assertEqual([(row["a"], row["b"]) for row in result["pairs"]], [("lib/a", "lib/b")])
        self.assertEqual(result["spread"]["median"], 2)

    def test_a_facade_file_counts_with_its_directory(self):
        history = [("c1", "one", ["lib/app/orders.ex", "lib/app/orders/total.ex", "lib/app/billing.ex"])]
        result = analyze(history, lambda name: True, depth=3, min_shared=1)
        self.assertEqual([(row["a"], row["b"]) for row in result["pairs"]],
                         [("lib/app/billing", "lib/app/orders")])

    def test_only_elixir_files_lose_their_extension_when_grouped(self):
        self.assertEqual(group("assets/package.json", 2), "assets/package.json")
        self.assertEqual(group("lib/app.ex", 2), "lib/app")

    def test_deleted_files_form_no_pair(self):
        self.assertEqual(self.run_analysis(exists=lambda name: "y.ex" not in name)["pairs"], [])


if __name__ == "__main__":
    unittest.main()
