from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from config.settings import (
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

from src.data_pipeline.metadata_extractor import (
    enrich_metadata
)


def split_documents(
    documents,
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
):

    if chunk_size <= 0:
        raise ValueError(
            "Chunk size must be greater than zero."
        )

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
        length_function=len
    )

    chunks = text_splitter.split_documents(documents)

    chunks = enrich_metadata(chunks)

    return chunks