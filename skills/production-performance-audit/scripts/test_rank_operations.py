"""Exercise aggregate ranking with synthetic windows and no APM access."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

from rank_operations import rank


BASE = {"operation": "op1", "count": 20, "total_ms": 18000, "over_1s": 2, "p95_ms": 1300}


class RankingTest(unittest.TestCase):
    def test_different_operations_lead_each_metric(self):
        result = rank([
            BASE,
            {"operation": "op2", "count": 100, "total_ms": 1000, "over_1s": 0, "p95_ms": 20},
            {"operation": "op3", "count": 10, "total_ms": 8000, "over_1s": 5, "p95_ms": 1500},
            {"operation": "op4", "count": 1, "total_ms": 7000, "over_1s": 1, "p95_ms": 7000},
        ])
        self.assertEqual({k: v[0] for k, v in result["rankings"].items()}, {
            "total_ms": "op1", "count": "op2", "over_1s": "op3", "p95_ms": "op4",
        })
        self.assertEqual(result["operations"]["op1"]["mean_ms"], 900)
        self.assertEqual(result["operations"]["op1"]["over_1s_percent"], 10)
        self.assertEqual(result["operations"]["op2"]["over_1s_percent"], 0)

    def test_ties_are_stable_and_duplicate_percentiles_never_merged(self):
        rows = [dict(BASE, operation="op10"), dict(BASE, operation="op2")]
        self.assertEqual(rank(rows)["rankings"]["total_ms"], ["op2", "op10"])
        with self.assertRaises(ValueError):
            rank([BASE, dict(BASE, p95_ms=100)])

    def test_bad_or_missing_aggregates_are_not_treated_as_zero(self):
        for rows in ([], {}, [{}], [None], [dict(BASE, count=0)], [dict(BASE, over_1s=21)],
                     [dict(BASE, count=True)], [dict(BASE, p95_ms=None)], [dict(BASE, p95_ms=float("nan"))],
                     [dict(BASE, total_ms=-1)], [dict(BASE, total_ms=2000)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                rank(rows)

    def test_cli_rejects_private_labels_and_raw_fields_without_echoing_them(self):
        script = Path(__file__).with_name("rank_operations.py")
        for extra in ({"operation": "secret@example.com"}, {"query": "secret"}, {"p95_ms": "secret"}):
            result = subprocess.run([sys.executable, str(script)], input=json.dumps([dict(BASE, **extra)]),
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("secret", result.stderr)


if __name__ == "__main__":
    unittest.main()
