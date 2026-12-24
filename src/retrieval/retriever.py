from src.retrieval.vector_store import get_vector_store


def retrieve_guideline_sections(
    question,
    k=5
):

    if not question or not question.strip():
        raise ValueError(
            "Please enter a valid question."
        )

    if k <= 0:
        raise ValueError(
            "The number of results must be positive."
        )

    database = get_vector_store()

    results = database.similarity_search_with_score(
        question,
        k=k
    )

    retrieved_sections = []

    for document, distance in results:

        retrieved_sections.append({

            "text": document.page_content,

            "source_file": document.metadata.get(
                "source_file",
                "unknown"
            ),

            "page_number": document.metadata.get(
                "page_number",
                "unknown"
            ),

            "guideline_code": document.metadata.get(
                "guideline_code",
                "unknown"
            ),

            "guideline_version": document.metadata.get(
                "guideline_version",
                "unknown"
            ),

            "recommendation_ids": document.metadata.get(
                "recommendation_ids",
                "not_detected"
            ),

            "chunk_id": document.metadata.get(
                "chunk_id",
                "unknown"
            ),

            "distance": float(distance)

        })

    return retrieved_sections