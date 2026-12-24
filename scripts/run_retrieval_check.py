
import argparse
import sys
from pathlib import Path

# Identify the project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Add project root to Python path
sys.path.insert(0, str(PROJECT_ROOT))

# Import the existing retrieval function
from src.retrieval.retriever import retrieve_guideline_sections


def main():
    parser = argparse.ArgumentParser(
        description="Test retrieval from NICE NG28 medical guidelines"
    )

    parser.add_argument(
        "question",
        help="Question to search in the NICE guideline"
    )

    parser.add_argument(
        "--k",
        type=int,
        default=5,
        help="Number of guideline sections to retrieve"
    )

    args = parser.parse_args()

    try:
        # Execute retrieval
        results = retrieve_guideline_sections(
            args.question,
            k=args.k
        )

        print("\n" + "=" * 70)
        print("NICE NG28 RETRIEVAL TEST")
        print("=" * 70)

        print(f"\nQuestion: {args.question}")
        print(f"Requested results: {args.k}")
        print(f"Retrieved results: {len(results)}")

        if not results:
            print("\nNo matching guideline sections found.")
            return

        # Display retrieved guideline sections
        for index, item in enumerate(results, start=1):

            print("\n" + "-" * 70)
            print(f"RESULT {index}")
            print("-" * 70)

            print(f"Source file: {item['source_file']}")
            print(f"Guideline: {item['guideline_code']}")
            print(f"Version: {item['guideline_version']}")
            print(f"Page number: {item['page_number']}")
            print(
                f"Recommendation IDs: "
                f"{item['recommendation_ids']}"
            )
            print(f"Chunk ID: {item['chunk_id']}")
            print(f"Distance: {item['distance']:.4f}")

            print("\nRetrieved guideline text:")
            print(item["text"])

        print("\n" + "=" * 70)
        print("RETRIEVAL TEST COMPLETED")
        print("=" * 70)

    except Exception as error:
        print(f"\nRetrieval test failed: {error}")
        raise


if __name__ == "__main__":
    main()
