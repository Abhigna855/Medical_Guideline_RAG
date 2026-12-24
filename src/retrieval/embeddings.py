from langchain_ollama import OllamaEmbeddings

from config.settings import (
    EMBEDDING_MODEL,
    OLLAMA_BASE_URL
)


def get_embedding_function():

    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL)

    return embeddings