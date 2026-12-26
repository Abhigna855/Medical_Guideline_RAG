from src.retrieval.vector_store import get_vector_store


def _expanded_query(question):
    text = question.strip().lower()
    expanded = [text]
    # Keep rewrites tied to the user's topic. Generic additions such as "overview"
    # often pull in loosely related guideline chunks and bury the useful passage.
    if "type 2 diabetes" in text and any(term in text for term in ("what is", "define", "meaning")):
        expanded.extend((
            "type 2 diabetes adults guideline",
            "adults with type 2 diabetes management recommendations",
        ))
    elif text.startswith("what is") or text.startswith("what are"):
        subject = text.removeprefix("what is").removeprefix("what are").strip(" ?")
        expanded.append(subject)
    if "hba1c" in text:
        expanded.append(f"{text} HbA1c measurement target monitoring")
    if "metformin" in text:
        expanded.append(f"{text} metformin prescription initial treatment")
    if "symptom" in text:
        expanded.append(f"{text} signs clinical features")
    if "blood glucose monitoring" in text or "flash glucose" in text:
        expanded.append(f"{text} glucose monitoring indications recommendations")
    return expanded


def _rerank_results(results, question):
    """Downrank title/footer-only chunks and prefer recommendation-bearing text."""
    terms = {
        term
        for term in question.lower().replace("?", " ").replace("'", " ").split()
        if len(term) >= 4
        and term not in {"what", "which", "when", "where", "does", "should", "with", "about"}
    }
    ranked = []
    seen_text = set()
    for document, distance in results:
        text = document.page_content.lower()
        if "published:" in text and "recommendations" not in text:
            continue

        text_key = " ".join(text.split())[:500]
        if text_key in seen_text:
            continue
        seen_text.add(text_key)

        overlap = sum(1 for term in terms if term in text)
        overlap_ratio = overlap / max(len(terms), 1)

        recommendation_ids = document.metadata.get("recommendation_ids", "not_detected")
        if len(text.strip()) < 250:
            overlap_ratio -= 0.35
        if "recommendation" in text or recommendation_ids not in ("", "not_detected", None):
            overlap_ratio += 0.10

        if "published:" in text and "recommendations" not in text:
            overlap_ratio -= 0.40

        ranked.append((document, distance, overlap_ratio))

    ranked.sort(key=lambda item: (item[1] - item[2] * 0.20, item[1]))
    return [(document, distance) for document, distance, _ in ranked]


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
    fetch_count = max(k * 3, 15)

    merged = {}
    for query in _expanded_query(question):
        for document, distance in database.similarity_search_with_score(query, k=fetch_count):
            chunk_id = document.metadata.get("chunk_id")
            identity = chunk_id or f"{document.metadata.get('page_number')}:{document.page_content}"
            previous = merged.get(identity)
            if previous is None or distance < previous[1]:
                merged[identity] = (document, float(distance))

    results = [
        (document, distance)
        for document, distance in sorted(merged.values(), key=lambda item: item[1])
    ]
    results = _rerank_results(results, question)[:k]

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
