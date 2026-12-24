import tempfile
import unittest
from pathlib import Path

from blocks import matches, sources


class BlocksTest(unittest.TestCase):
    def test_directory_scans_preserve_non_elixir_syntax_and_ignore_dependencies(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            left, right = root / "a.ts", root / "b.tsx"
            left.write_text("import x from 'x'\n\n#private = x;\n")
            right.write_text("\n" + left.read_text())
            (root / "node_modules").mkdir()
            (root / "node_modules/c.ts").write_text(left.read_text())
            (root / "other.py").write_text("print(1)\n")
            self.assertEqual(matches(sources(root), 2), [(2, f"{left}:1", f"{right}:2")])
            self.assertEqual(set(sources(root)), {left, right, root / "other.py"})

    def test_project_extensions_override_defaults_without_filtering_explicit_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            custom, other = root / "a.custom", root / "b.ex"
            custom.touch()
            other.touch()
            self.assertEqual(list(sources(root, {".custom"})), [custom])
            self.assertEqual(list(sources(other, {".custom"})), [other])

    def test_runs_preserve_source_lines_and_rank_by_length(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            left, right = root / "a.ex", root / "b.ex"
            left.write_text('  @doc """\na\nb\n"""\na\nb\nleft\nc\nd\ne\n')
            right.write_text("# heading\na\n  b\nright\nc\n\nd\ne\n")
            (root / "ignore.md").write_text(left.read_text())
            self.assertEqual(matches(sources(root), 2), [
                (3, f"{left}:8", f"{right}:5"),
                (2, f"{left}:5", f"{right}:2"),
            ])
            self.assertEqual(matches([left, right], 4), [])
            self.assertEqual(matches([left, left], 2), [])


if __name__ == "__main__":
    unittest.main()
