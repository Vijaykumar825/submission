import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from part2.guardrails import Guardrail, GuardrailViolation


class TestGuardrails(unittest.TestCase):

    def setUp(self):
        self.g = Guardrail()

    # static analysis tests

    def test_catches_requests(self):
        with self.assertRaises(GuardrailViolation):
            self.g.static_analysis("import requests")

    def test_catches_urllib(self):
        with self.assertRaises(GuardrailViolation):
            self.g.static_analysis("import urllib")

    def test_catches_random_import(self):
        with self.assertRaises(GuardrailViolation):
            self.g.static_analysis("import random")

    def test_catches_from_random(self):
        with self.assertRaises(GuardrailViolation):
            self.g.static_analysis("from random import choice")

    def test_catches_random_call(self):
        with self.assertRaises(GuardrailViolation):
            self.g.static_analysis("x = random()")

    def test_allows_math(self):
        # should be fine
        code = "import math\nx = math.sqrt(4)"
        result = self.g.static_analysis(code)
        self.assertEqual(result, [])

    def test_allows_if_statements(self):
        code = "if x < 0.3:\n    y = True"
        result = self.g.static_analysis(code)
        self.assertEqual(result, [])

    # hardcoded value tests

    def test_finds_magic_numbers(self):
        code = "x = 42"
        issues = self.g.check_hardcoded(code)
        self.assertTrue(len(issues) > 0)

    def test_allows_spec_values(self):
        code = "MIN = 0.3\nMAX = 3.0"
        issues = self.g.check_hardcoded(code, allowed={0.3, 3.0})
        self.assertEqual(issues, [])

    # input validation tests

    def test_rejects_non_list_input(self):
        with self.assertRaises(GuardrailViolation):
            self.g.validate_input_schema("wrong")

    def test_rejects_missing_field(self):
        bad = [{"ticker": "A", "raw_score": 10, "sector": "tech"}]
        with self.assertRaises(GuardrailViolation):
            self.g.validate_input_schema(bad)

    def test_rejects_bad_type(self):
        bad = [{"ticker": 123, "raw_score": 10, "confidence": 0.5, "sector": "tech"}]
        with self.assertRaises(GuardrailViolation):
            self.g.validate_input_schema(bad)

    def test_rejects_bad_confidence(self):
        bad = [{"ticker": "A", "raw_score": 10, "confidence": 1.5, "sector": "tech"}]
        with self.assertRaises(GuardrailViolation):
            self.g.validate_input_schema(bad)

    def test_accepts_good_input(self):
        good = [{"ticker": "A", "raw_score": 10.5, "confidence": 0.9, "sector": "tech"}]
        self.g.validate_input_schema(good)  # shouldnt raise

    # output validation tests

    def test_rejects_non_list_output(self):
        with self.assertRaises(GuardrailViolation):
            self.g.validate_output_schema({"bad": "data"})

    def test_rejects_missing_output_field(self):
        bad = [{"ticker": "A", "final_score": 1.0, "sector": "x", "excluded": False}]
        with self.assertRaises(GuardrailViolation):
            self.g.validate_output_schema(bad)

    def test_rejects_score_out_of_bounds(self):
        bad = [{
            "ticker": "A", "final_score": 5.0, "sector": "x",
            "excluded": False, "exclusion_reason": None
        }]
        with self.assertRaises(GuardrailViolation):
            self.g.validate_output_schema(bad)

    def test_accepts_good_output(self):
        good = [{
            "ticker": "A", "final_score": 1.5, "sector": "tech",
            "excluded": False, "exclusion_reason": None
        }]
        self.g.validate_output_schema(good)

    # determinism test

    def test_determinism_passes(self):
        def simple(x):
            return x * 2
        result = self.g.check_determinism(simple, [5])
        self.assertTrue(result)

    def test_determinism_fails(self):
        import random
        def nondeterministic(x):
            return x + random.random()
        with self.assertRaises(GuardrailViolation):
            self.g.check_determinism(nondeterministic, [5])


if __name__ == "__main__":
    unittest.main()
