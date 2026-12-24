from langchain_chroma import Chroma

from config.settings import (
    VECTOR_DB_DIR,
    CHROMA_COLLECTION
)

from src.retrieval.embeddings import (
    get_embedding_function
)


def get_vector_store():

    VECTOR_DB_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    vector_store = Chroma(
        collection_name=CHROMA_COLLECTION,
        persist_directory=str(VECTOR_DB_DIR),
        embedding_function=get_embedding_function()
    )

    return vector_store


def reset_vector_store():

    import shutil

    if VECTOR_DB_DIR.exists():

        shutil.rmtree(VECTOR_DB_DIR)

    VECTOR_DB_DIR.mkdir(
        parents=True,
        exist_ok=True
    )