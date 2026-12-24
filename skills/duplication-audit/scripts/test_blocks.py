import tempfile
import unittest
from pathlib import Path

from blocks import matches, sources


class BlocksTest(unittest.TestCase):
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
