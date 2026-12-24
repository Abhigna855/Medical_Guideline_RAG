
import json
from pathlib import Path

from config.settings import PROCESSED_DATA_DIR
from src.retrieval.vector_store import get_vector_store


def test_processed_json_files_exist():
    extracted_file = PROCESSED_DATA_DIR / "extracted_documents.json"
    chunks_file = PROCESSED_DATA_DIR / "guideline_chunks.json"

    assert extracted_file.exists()
    assert chunks_file.exists()


def test_processed_json_files_are_valid():
    extracted_file = PROCESSED_DATA_DIR / "extracted_documents.json"
    chunks_file = PROCESSED_DATA_DIR / "guideline_chunks.json"

    with open(extracted_file, "r", encoding="utf-8") as file:
        extracted_data = json.load(file)

    with open(chunks_file, "r", encoding="utf-8") as file:
        chunks_data = json.load(file)

    assert isinstance(extracted_data, list)
    assert isinstance(chunks_data, list)
    assert len(extracted_data) > 0
    assert len(chunks_data) > 0


def test_vector_database_contains_records():
    vector_store = get_vector_store()

    collection_data = vector_store._collection.get(
        limit=1,
        include=["documents", "metadatas"]
    )

    assert len(collection_data["ids"]) > 0
    assert collection_data["documents"][0]
    assert collection_data["metadatas"][0]

