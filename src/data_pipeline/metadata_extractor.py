import re


# Example: 1.5.1, 1.5.7, 1.10.1
RECOMMENDATION_PATTERN = re.compile(
    r"\b\d+\.\d+\.\d+\b"
)


def enrich_metadata(documents):

    for document in documents:

        recommendation_ids = sorted(
            set(
                RECOMMENDATION_PATTERN.findall(
                    document.page_content
                )
            )
        )

        if recommendation_ids:
            document.metadata["recommendation_ids"] = (
                ", ".join(recommendation_ids)
            )
        else:
            document.metadata["recommendation_ids"] = (
                "not_detected"
            )

    return documents