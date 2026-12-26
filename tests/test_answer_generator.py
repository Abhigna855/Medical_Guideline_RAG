import unittest
from unittest.mock import patch

from src.agents.answer_generator import NOT_FOUND, build_context, generate_answer

SOURCES = [{"page_number": 8, "recommendation_ids": "1.5.1", "text": "Measure HbA1c."}]


class TestAnswerGenerator(unittest.TestCase):
    def test_context_is_numbered_with_page_and_text(self):
        context = build_context(SOURCES * 2)
        for expected in ("[1]", "[2]", "page 8", "1.5.1", "Measure HbA1c."):
            self.assertIn(expected, context)

    @patch("src.agents.answer_generator.ChatOllama")
    def test_no_sources_skips_model(self, model):
        self.assertEqual(generate_answer("Question?", []), NOT_FOUND)
        model.assert_not_called()

    @patch("src.agents.answer_generator.ChatOllama")
    def test_sends_evidence_and_strips_reply(self, model):
        model.return_value.invoke.return_value.content = "  Measure it [1].  "
        self.assertEqual(generate_answer("How often?", SOURCES), "Measure it [1].")
        messages = model.return_value.invoke.call_args.args[0]
        self.assertIn(NOT_FOUND, messages[0][1])
        self.assertIn("Measure HbA1c.", messages[1][1])
        self.assertIn("How often?", messages[1][1])
        self.assertEqual(model.call_args.kwargs["temperature"], 0)
        self.assertEqual(model.call_args.kwargs["top_p"], 0.1)
        self.assertGreater(model.call_args.kwargs["repeat_penalty"], 1)


if __name__ == "__main__":
    unittest.main()