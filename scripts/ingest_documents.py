import argparse
import sys

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(PROJECT_ROOT)
)

from src.data_pipeline.ingestion import ingest_all_pdfs
from src.retrieval.vector_store import reset_vector_store


def main():

    parser = argparse.ArgumentParser(
        description="NICE guideline document ingestion"
    )

    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset the existing ChromaDB before ingestion"
    )

    args = parser.parse_args()

    try:

        if args.reset:

            reset_vector_store()

            print("Existing vector database reset.")

        summary = ingest_all_pdfs()

        print("\nDOCUMENT INGESTION COMPLETED")

        print("-" * 45)

        for key, value in summary.items():

            print(f"{key}: {value}")

        print("-" * 45)

    except Exception as error:

        print(f"\nIngestion failed: {error}")

        raise


if __name__ == "__main__":
    main()