import hashlib
import json
from pathlib import Path

from langchain_core.documents import Document

from config.settings import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR
)

from src.data_pipeline.pdf_loader import load_pdf
from src.data_pipeline.text_cleaner import clean_documents
from src.data_pipeline.chunker import split_documents

from src.retrieval.vector_store import get_vector_store


def stable_chunk_id(document):

    source = document.metadata.get(
        "source_file",
        "unknown"
    )

    page = document.metadata.get(
        "page_number",
        "unknown"
    )

    content = document.page_content

    unique_text = (
        f"{source}|{page}|{content}"
    )

    return hashlib.sha256(
        unique_text.encode("utf-8")
    ).hexdigest()


def save_documents_json(documents, output_path):

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    records = []

    for document in documents:

        records.append({
            "page_content": document.page_content,
            "metadata": document.metadata
        })

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=4
        )


def ingest_all_pdfs():

    RAW_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    pdf_files = sorted(
        RAW_DATA_DIR.glob("*.pdf")
    )

    if not pdf_files:

        raise FileNotFoundError(
            f"No PDF documents found in {RAW_DATA_DIR}"
        )

    all_pages = []

    # 1. Extract text from every PDF
    for pdf_file in pdf_files:

        pages = load_pdf(pdf_file)

        all_pages.extend(pages)

    # 2. Clean extracted text
    clean_pages = clean_documents(all_pages)

    # 3. Split documents into chunks
    chunks = split_documents(clean_pages)

    # 4. Generate stable chunk IDs
    for chunk in chunks:

        chunk.metadata["chunk_id"] = (
            stable_chunk_id(chunk)
        )

    # 5. Save extracted documents and chunks
    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    save_documents_json(
        clean_pages,
        PROCESSED_DATA_DIR / "extracted_documents.json"
    )

    save_documents_json(
        chunks,
        PROCESSED_DATA_DIR / "guideline_chunks.json"
    )

    # 6. Connect to ChromaDB
    database = get_vector_store()

    existing_data = database.get(
        include=["metadatas"]
    )

    existing_ids = set(
        existing_data["ids"]
    )

    # 7. Avoid inserting duplicate chunks
    new_chunks = [
        chunk
        for chunk in chunks
        if chunk.metadata["chunk_id"] not in existing_ids
    ]

    # 8. Add new chunks in bounded batches to avoid oversized embedding requests.
    batch_size = 32
    for batch_start in range(0, len(new_chunks), batch_size):
        batch = new_chunks[batch_start:batch_start + batch_size]
        database.add_documents(
            documents=batch,
            ids=[
                chunk.metadata["chunk_id"]
                for chunk in batch
            ]
        )

    # 9. Return ingestion summary
    summary = {
        "pdf_files_processed": len(pdf_files),
        "pages_extracted": len(clean_pages),
        "chunks_created": len(chunks),
        "new_chunks_indexed": len(new_chunks),
        "existing_chunks_skipped": (
            len(chunks) - len(new_chunks)
        )
    }

    return summary