"""Run one question through the full agent workflow and print each step.

Usage (from the project root):
    python -m scripts.run_agent_check "What is the HbA1c target?" --k 5
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agents.answer_generator import generate_answer
from src.agents.query_classifier import classify_query
from src.agents.response_formatter import source_details, source_label
from src.agents.safety_checker import EMERGENCY_MESSAGE, check_answer
from src.retrieval.retriever import retrieve_guideline_sections


def main():
    parser = argparse.ArgumentParser(description="Test the NICE NG28 agent workflow")
    parser.add_argument("question", help="Question to ask")
    parser.add_argument("--k", type=int, default=5, help="Number of sections to retrieve")
    args = parser.parse_args()

    query_type = classify_query(args.question)
    print(f"\nQuestion: {args.question}")
    print(f"Step 1 - query type: {query_type}")
    if query_type == "emergency":
        print(f"\n{EMERGENCY_MESSAGE}")
        return

    sources = retrieve_guideline_sections(args.question, k=args.k)
    print(f"Step 2 - sections retrieved: {len(sources)}")
    if not sources:
        print("\nNothing retrieved. Run: python -m scripts.ingest_documents")
        return

    answer = generate_answer(args.question, sources)
    print(f"Step 3 - answer:\n{answer}")

    warnings = check_answer(answer, sources, query_type)
    print(f"\nStep 4 - safety warnings: {len(warnings)}")
    for warning in warnings:
        print(f"  - {warning}")

    print("\nSources:")
    for number, source in enumerate(sources, 1):
        print(f"{source_label(number, source)}\n    {source_details(source)}")


if __name__ == "__main__":
    main()