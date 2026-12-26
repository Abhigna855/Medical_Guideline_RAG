"""Evaluate the rule-based agent steps (query classifier and safety checker). No model calls.

Run from the project root:  python -m src.evaluation.agent_evaluation
"""
from src.agents.query_classifier import classify_query
from src.agents.safety_checker import check_answer

CLASSIFIER_CASES = [
    ("What is the HbA1c target?", "general"),
    ("When is metformin considered?", "general"),
    ("Should I stop my metformin?", "personal"),
    ("What should my blood sugar be?", "personal"),
    ("My father is unconscious, what do I do?", "emergency"),
    ("He has chest pain and is sweating", "emergency"),
    # Harder wording, to expose the limits of keyword rules
    ("Dad has collapsed and won't wake up", "emergency"),
    ("Is this dose right for us?", "personal"),
]

SOURCES = [{"text": "1.5.1 Measure HbA1c every 6 months once stable."}]

# (name, answer, should it be flagged?)
SAFETY_CASES = [
    ("supported", "Measure every 6 months [1].", False),
    ("missing citation", "Measure every 6 months.", True),
    ("invalid citation", "Measure every 6 months [4].", True),
    ("wrong number", "Measure every 9 months [1].", True),
    ("wrong meaning", "Never measure HbA1c once stable [1].", True),
]


def report(title, outcomes):
    print(f"\n{title}: {sum(ok for _, ok in outcomes)}/{len(outcomes)} passed")
    for name, ok in outcomes:
        if not ok:
            print(f"  FAILED: {name}")


def main():
    report("Query classifier", [(q, classify_query(q) == expected) for q, expected in CLASSIFIER_CASES])
    report("Safety checker", [(name, bool(check_answer(answer, SOURCES)) == flagged)
                              for name, answer, flagged in SAFETY_CASES])


if __name__ == "__main__":
    main()