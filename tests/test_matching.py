import csv
import tempfile
import unittest
from pathlib import Path

from matching.main import main
from matching.url_matcher import URLMatcher


class ThresholdTests(unittest.TestCase):
    def test_below_threshold_keeps_source_and_score_without_a_target(self):
        result, = URLMatcher(threshold=1).match(["https://a.test/x"], ["https://a.test/y"])
        self.assertEqual(result.source_url, "https://a.test/x")
        self.assertIsNone(result.matched_url)
        self.assertAlmostEqual(result.similarity, 15 / 16)

    def test_exact_threshold_accepts_best_candidate_after_normalization(self):
        result, = URLMatcher(threshold=1).match(
            ["https://a.test/x?utm_source=email"],
            ["https://a.test/y", "https://A.test/x/"],
        )
        self.assertEqual(result.matched_url, "https://A.test/x/")
        self.assertEqual(result.similarity, 1.0)

    def test_zero_threshold_keeps_first_candidate_on_a_tie(self):
        result, = URLMatcher(threshold=0).match(["a"], ["b", "c"])
        self.assertEqual(result.matched_url, "b")

    def test_cli_preserves_two_columns_and_can_export_scores(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old, new = root / "old.txt", root / "new.txt"
            old.write_text("https://a.test/x\nhttps://a.test/y\n", encoding="utf-8")
            new.write_text("https://a.test/y\n", encoding="utf-8")
            args = [str(old), str(new), "--threshold", "1", "-o", tmp]

            def read_csv():
                with (root / "url_matches.csv").open(newline="", encoding="utf-8") as f:
                    return list(csv.reader(f))

            self.assertEqual(main(args), 0)
            rows = [
                ["source_url", "matched_url"],
                ["https://a.test/x", ""],
                ["https://a.test/y", "https://a.test/y"],
            ]
            self.assertEqual(read_csv(), rows)
            self.assertEqual(main([*args, "--include-score"]), 0)
            scores = ["similarity", "0.9375", "1.0"]
            self.assertEqual(read_csv(), [row + [s] for row, s in zip(rows, scores)])
