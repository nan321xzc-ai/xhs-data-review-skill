import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import analyze

ROWS = [
    {"date": "2026-12-22 20:00", "title": "时钟", "type": "时钟",
     "impressions": 67000, "views": 4422, "ctr": 6.6, "likes": 320,
     "saves": 326, "comments": 41, "followers": 58,
     "engage": 687, "save_rate": 7.4},
    {"date": "2026-12-25 20:00", "title": "雪景", "type": "雪景",
     "impressions": 3200, "views": 195, "ctr": 6.1, "likes": 12,
     "saves": 5, "comments": 2, "followers": 0,
     "engage": 19, "save_rate": 2.6},
]


class Analyze(unittest.TestCase):
    def test_hour(self):
        self.assertEqual(analyze.hour_of("2026-12-22 20:00"), 20)
        self.assertIsNone(analyze.hour_of("2026-12-22"))

    def test_diagnose_low_distribution(self):
        row = dict(ROWS[1], impressions=100)
        self.assertIn("分发不足", analyze.diagnose(row, 6.5, 5.0))

    def test_report(self):
        text = analyze.report(ROWS)
        self.assertIn("类型表现", text)
        self.assertIn("20:00", text)

    def test_load_example(self):
        path = os.path.join(os.path.dirname(__file__), "..",
                            "examples", "data.csv")
        rows = analyze.load(path)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["type"], "时钟")


if __name__ == "__main__":
    unittest.main()
