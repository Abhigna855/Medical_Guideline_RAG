"""Shape the agent output for display."""


def format_response(question, query_type, answer, sources=None, warnings=None):
    return {
        "question": question,
        "type": query_type,
        "answer": answer,
        "sources": sources or [],
        "warnings": warnings or [],
    }


def source_label(number, source):
    return f"[{number}] {source['guideline_code']}, PDF page {source['page_number']}"


def source_details(source):
    return (f"Recommendations: {source['recommendation_ids']} | {source['guideline_version']} | "
            f"Distance: {source['distance']:.3f}")