"""Agent step 4: rule-based safety checks. They flag problems but cannot prove correctness."""
import re

from src.agents.answer_generator import NOT_FOUND

EMERGENCY_MESSAGE = (
    "This may be an emergency. Call your local emergency number "
    "(112 in India, 999 in the UK) or get urgent medical help now."
)
PERSONAL_WARNING = (
    "This is general guideline information, not advice about you. "
    "Please speak to a doctor or diabetes nurse."
)
NUMBER = r"\d+(?:\.\d+)*"


def check_answer(answer, sources, query_type="general"):
    """Return a list of warnings for the user."""
    warnings = []
    if NOT_FOUND not in answer:
        # A citation may point to one source ([2]) or a group ([2, 5]).
        citation_groups = re.findall(r"\[\s*(\d+(?:\s*,\s*\d+)*)\s*\]", answer)
        cited = {
            int(number)
            for group in citation_groups
            for number in re.findall(r"\d+", group)
        }
        if not cited or any(n < 1 or n > len(sources) for n in cited):
            warnings.append("Citations are missing or invalid. Check the answer against the sources.")
        source_text = " ".join(s["text"] for s in sources)
        claims = re.sub(r"\[\s*\d+(?:\s*,\s*\d+)*\s*\]", "", answer)
        unsupported = set(re.findall(NUMBER, claims)) - set(re.findall(NUMBER, source_text))
        if unsupported:
            warnings.append(f"Numbers not found in the sources: {', '.join(sorted(unsupported))}")
    if query_type == "personal":
        warnings.append(PERSONAL_WARNING)
    return warnings
