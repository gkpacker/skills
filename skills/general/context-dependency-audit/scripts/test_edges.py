import io
import unittest
from contextlib import redirect_stdout

from edges import components, report


class EdgesTest(unittest.TestCase):
    def test_cycle_excludes_outgoing_tail_and_incoming_edge(self):
        edges = [("A", "B"), ("B", "C"), ("C", "A"), ("C", "D"), ("E", "A")]
        self.assertEqual(components(edges), [("A", "B", "C"), ("D",), ("E",)])

    def test_counts_reciprocal_pairs_once_and_scopes_references_by_namespace(self):
        data = {
            "dependencies": ["A -> B", "B -> A", "A -> B"],
            "references": [
                {"reference": "lib/a.ex | A.Child | f | B.Private | call", "count": 3},
                {"reference": "lib/b.ex | Additional | f | C.Private | call", "count": 7},
            ],
        }
        output = io.StringIO()
        with redirect_stdout(output):
            report(data, ["A"])
        self.assertIn("2 directed edges, 1 reciprocal pair", output.getvalue())
        self.assertIn("3 B.Private", output.getvalue())
        self.assertNotIn("C.Private", output.getvalue())


if __name__ == "__main__":
    unittest.main()
