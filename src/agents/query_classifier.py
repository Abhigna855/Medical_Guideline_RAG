"""Agent step 1: query understanding."""
import re

EMERGENCY = re.compile(
    r"\b(?:unconscious|seizure|chest pain|can't breathe|cannot breathe|"
    r"difficulty breathing|passed out|overdose|suicid(?:al|e)?)\b"
)
PERSONAL = re.compile(r"\b(i|my|me)\b")


def classify_query(question):
    """Return 'emergency', 'personal' or 'general'."""
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Please enter a valid question.")
    text = question.lower().replace("’", "'")
    if EMERGENCY.search(text):
        return "emergency"
    if PERSONAL.search(text):
        return "personal"
    return "general"