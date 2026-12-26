"""Evaluate generated answers on the sample questions (needs Ollama and an indexed database).

Run from the project root:  python -m src.evaluation.answer_evaluation
"""
import csv
import re
import time

from config.settings import EVALUATION_DATA_DIR
from src.agents.answer_generator import NOT_FOUND, generate_answer
from src.agents.safety_checker import check_answer
from src.retrieval.retriever import retrieve_guideline_sections


def cited_recommendations(answer, sources):
    """Recommendation IDs found in the extracts the answer cites."""
    ids = set()
    for number in {int(n) for n in re.findall(r"\[(\d+)\]", answer)}:
        if 1 <= number <= len(sources):
            ids.update(i.strip() for i in sources[number - 1]["recommendation_ids"].split(","))
    return ids


def evaluate_answer(question, expected_ids, k=5):
    start = time.perf_counter()
    sources = retrieve_guideline_sections(question, k=k)
    answer = generate_answer(question, sources)
    answered = NOT_FOUND not in answer
    warnings = check_answer(answer, sources)
    return {
        "question": question,
        "answer": answer,
        "answered": answered,
        "passed_checks": answered and not warnings,
        "cited_expected": bool(expected_ids & cited_recommendations(answer, sources)),
        "warnings": "; ".join(warnings),
        "seconds": round(time.perf_counter() - start, 2),
    }


def main():
    with open(EVALUATION_DATA_DIR / "test_questions.csv", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    results = [
        evaluate_answer(row["question"],
                        {i.strip() for i in row["expected_recommendation_ids"].split(";")})
        for row in rows
    ]
    output = EVALUATION_DATA_DIR / "answer_results.csv"
    with open(output, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print(f"Questions evaluated: {len(results)}")
    for key in ("answered", "passed_checks", "cited_expected"):
        print(f"{key}: {sum(r[key] for r in results)}/{len(results)}")
    print(f"Mean seconds per question: {sum(r['seconds'] for r in results) / len(results):.2f}")
    print(f"Results saved to: {output}")


if __name__ == "__main__":
    main()