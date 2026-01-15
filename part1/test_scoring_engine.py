import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from part1.scoring_engine import ScoringEngine


class TestScoringEngine(unittest.TestCase):

    def setUp(self):
        self.engine = ScoringEngine()

    def test_basic(self):
        preds = [
            {"ticker": "A", "raw_score": 10, "confidence": 0.9, "sector": "tech"},
            {"ticker": "B", "raw_score": 20, "confidence": 0.8, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        self.assertEqual(len(result), 2)

    def test_zscore_math(self):
        # mean=15 stddev=5, so A should be -1 and B should be +1
        preds = [
            {"ticker": "A", "raw_score": 10, "confidence": 1.0, "sector": "tech"},
            {"ticker": "B", "raw_score": 20, "confidence": 1.0, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        self.assertAlmostEqual(result[0]["final_score"], -1.0)
        self.assertAlmostEqual(result[1]["final_score"], 1.0)

    def test_confidence_mult(self):
        preds = [
            {"ticker": "A", "raw_score": 10, "confidence": 0.5, "sector": "tech"},
            {"ticker": "B", "raw_score": 20, "confidence": 0.5, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        # should be -0.5 and 0.5 after confidence adjustment
        self.assertAlmostEqual(result[0]["final_score"], -0.5)
        self.assertAlmostEqual(result[1]["final_score"], 0.5)

    def test_multiple_sectors(self):
        preds = [
            {"ticker": "A", "raw_score": 100, "confidence": 1.0, "sector": "tech"},
            {"ticker": "B", "raw_score": 200, "confidence": 1.0, "sector": "tech"},
            {"ticker": "C", "raw_score": 10, "confidence": 1.0, "sector": "fin"},
            {"ticker": "D", "raw_score": 20, "confidence": 1.0, "sector": "fin"},
        ]
        result = self.engine.process(preds)
        # both sectors should normalize independently
        self.assertAlmostEqual(result[0]["final_score"], -1.0)
        self.assertAlmostEqual(result[2]["final_score"], -1.0)

    def test_clipping(self):
        preds = [
            {"ticker": "A", "raw_score": 0, "confidence": 1.0, "sector": "tech"},
            {"ticker": "B", "raw_score": 100, "confidence": 1.0, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        for r in result:
            self.assertTrue(-3.0 <= r["final_score"] <= 3.0)

    def test_low_confidence_excluded(self):
        preds = [
            {"ticker": "A", "raw_score": 10, "confidence": 0.2, "sector": "tech"},
            {"ticker": "B", "raw_score": 20, "confidence": 0.9, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        self.assertTrue(result[0]["excluded"])
        self.assertIn("confidence", result[0]["exclusion_reason"])

    def test_low_normscore_excluded(self):
        # same scores = normalized is 0 = less than 0.5
        preds = [
            {"ticker": "A", "raw_score": 10, "confidence": 0.9, "sector": "tech"},
            {"ticker": "B", "raw_score": 10, "confidence": 0.9, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        self.assertTrue(result[0]["excluded"])

    def test_exclusion_reason_is_string(self):
        preds = [{"ticker": "A", "raw_score": 10, "confidence": 0.1, "sector": "tech"}]
        result = self.engine.process(preds)
        self.assertTrue(result[0]["excluded"])
        self.assertIsInstance(result[0]["exclusion_reason"], str)

    def test_zero_stddev(self):
        preds = [
            {"ticker": "A", "raw_score": 10, "confidence": 0.9, "sector": "tech"},
            {"ticker": "B", "raw_score": 10, "confidence": 0.9, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        self.assertEqual(result[0]["final_score"], 0.0)

    def test_empty_input(self):
        result = self.engine.process([])
        self.assertEqual(result, [])

    def test_single_item(self):
        preds = [{"ticker": "A", "raw_score": 50, "confidence": 0.9, "sector": "tech"}]
        result = self.engine.process(preds)
        self.assertEqual(len(result), 1)

    def test_bad_input_type(self):
        with self.assertRaises(TypeError):
            self.engine.process("not a list")

    def test_missing_field(self):
        preds = [{"ticker": "A", "raw_score": 10, "sector": "tech"}]
        with self.assertRaises(ValueError):
            self.engine.process(preds)

    def test_bad_confidence(self):
        preds = [{"ticker": "A", "raw_score": 10, "confidence": 1.5, "sector": "tech"}]
        with self.assertRaises(ValueError):
            self.engine.process(preds)

    def test_output_has_all_fields(self):
        preds = [
            {"ticker": "A", "raw_score": 10, "confidence": 0.9, "sector": "tech"},
        ]
        result = self.engine.process(preds)
        for key in ["ticker", "final_score", "sector", "excluded", "exclusion_reason"]:
            self.assertIn(key, result[0])


if __name__ == "__main__":
    unittest.main()
