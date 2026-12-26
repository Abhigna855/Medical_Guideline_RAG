import unittest

from src.agents.answer_generator import NOT_FOUND
from src.agents.safety_checker import PERSONAL_WARNING, check_answer

SOURCES = [{"text": "1.5.1 Measure HbA1c every 6 months once stable."}]


class TestSafetyChecker(unittest.TestCase):
    def test_supported_answer_has_no_warnings(self):
        self.assertEqual(check_answer("Every 6 months [1].", SOURCES), [])

    def test_missing_or_invalid_citation(self):
        for answer in ("Every 6 months.", "Every 6 months [4].", "Every 6 months [0]."):
            with self.subTest(answer=answer):
                self.assertIn("Citations", check_answer(answer, SOURCES)[0])

    def test_unsupported_number(self):
        self.assertIn("9", check_answer("Every 9 months [1].", SOURCES)[0])

    def test_not_found_reply_is_not_flagged(self):
        self.assertEqual(check_answer(NOT_FOUND, SOURCES), [])

    def test_personal_question_gets_warning(self):
        self.assertIn(PERSONAL_WARNING, check_answer("Every 6 months [1].", SOURCES, "personal"))


if __name__ == "__main__":
    unittest.main()