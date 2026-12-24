from langchain_core.documents import Document

from src.data_pipeline.chunker import split_documents


def test_chunker_preserves_metadata():

    documents = [
        Document(
            page_content=(
                "NICE recommendation 1.5.1. "
                * 100
            ),
            metadata={
                "page_number": 1,
                "source_file": "NICE_NG28.pdf"
            }
        )
    ]

    chunks = split_documents(
        documents,
        chunk_size=250,
        chunk_overlap=30
    )

    assert len(chunks) > 0

    assert all(
        chunk.metadata["page_number"] == 1
        for chunk in chunks
    )

    assert all(
        chunk.page_content.strip()
        for chunk in chunks
    )

    assert any(
        "1.5.1" in chunk.metadata["recommendation_ids"]
        for chunk in chunks
    )