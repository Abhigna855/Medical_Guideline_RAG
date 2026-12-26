import unittest

from src.agents.query_classifier import classify_query


class TestQueryClassifier(unittest.TestCase):
    def check(self, expected, *questions):
        for question in questions:
            with self.subTest(question=question):
                self.assertEqual(classify_query(question), expected)

    def test_general(self):
        self.check("general", "What is the HbA1c target?", "When is metformin considered?")

    def test_personal(self):
        self.check("personal", "Should I stop metformin?", "Is my reading too high?")

    def test_emergency(self):
        self.check("emergency", "He is unconscious", "She can’t breathe")

    def test_emergency_takes_priority_over_personal(self):
        self.check("emergency", "I have chest pain")


if __name__ == "__main__":
    unittest.main()