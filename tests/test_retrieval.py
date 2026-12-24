import pytest

from src.retrieval.retriever import (
    retrieve_guideline_sections
)


def test_retrieval_rejects_empty_question():

    with pytest.raises(ValueError):

        retrieve_guideline_sections("")


def test_retrieval_rejects_invalid_k():

    with pytest.raises(ValueError):

        retrieve_guideline_sections(
            "What is HbA1c?",
            k=0
        )


from src.retrieval.retriever import retrieve_guideline_sections


def test_retrieval_returns_relevant_hba1c_content():
    results = retrieve_guideline_sections(
        "How often should HbA1c be measured when treatment is stable?",
        k=5
    )

    assert len(results) > 0

    combined_text = " ".join(
        result["text"].lower() for result in results
    )

    assert "hba1c" in combined_text
    assert any(
        result["recommendation_ids"]
        and "1.5.1" in result["recommendation_ids"]
        for result in results
    )



def test_retrieval_returns_source_metadata():
    results = retrieve_guideline_sections(
        "What should individual sick day rules cover?",
        k=5
    )

    assert len(results) > 0

    first_result = results[0]

    assert first_result.get("source_file")
    assert first_result.get("page_number") is not None
    assert first_result.get("guideline_code")
    assert first_result.get("chunk_id")
