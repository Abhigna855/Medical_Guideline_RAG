import csv

from pathlib import Path

from config.settings import EVALUATION_DATA_DIR

from src.retrieval.retriever import (
    retrieve_guideline_sections
)


def evaluate_questions(csv_path, k=5):

    evaluation_results = []

    with open(
        csv_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            question = row["question"]

            expected_ids = {
                item.strip()
                for item in row[
                    "expected_recommendation_ids"
                ].split(";")
                if item.strip()
            }

            retrieved = retrieve_guideline_sections(
                question,
                k=k
            )

            retrieved_ids = set()

            for result in retrieved:

                ids = result[
                    "recommendation_ids"
                ].split(",")

                for recommendation_id in ids:

                    recommendation_id = (
                        recommendation_id.strip()
                    )

                    if (
                        recommendation_id
                        and recommendation_id != "not_detected"
                    ):

                        retrieved_ids.add(
                            recommendation_id
                        )

            matched_ids = (
                expected_ids.intersection(retrieved_ids)
            )

            recall_at_k = (
                len(matched_ids) / len(expected_ids)
                if expected_ids
                else 0.0
            )

            evaluation_results.append({

                "question": question,

                "expected_ids": ";".join(
                    sorted(expected_ids)
                ),

                "retrieved_ids": ";".join(
                    sorted(retrieved_ids)
                ),

                "matched_ids": ";".join(
                    sorted(matched_ids)
                ),

                "recall_at_k": round(
                    recall_at_k,
                    4
                ),

                "hit_at_k": bool(matched_ids)

            })

    return evaluation_results


def save_evaluation_results(results):

    output_file = (
        EVALUATION_DATA_DIR /
        "retrieval_results.csv"
    )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not results:
        raise ValueError("No evaluation results to save.")

    with open(
        output_file,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()

        writer.writerows(results)

    return output_file


def main():

    input_file = (
        EVALUATION_DATA_DIR /
        "test_questions.csv"
    )

    results = evaluate_questions(
        input_file,
        k=5
    )

    output_file = save_evaluation_results(
        results
    )

    mean_recall = (
        sum(item["recall_at_k"] for item in results)
        / len(results)
    )

    hit_rate = (
        sum(item["hit_at_k"] for item in results)
        / len(results)
    )

    print("\nRETRIEVAL EVALUATION")

    print("-" * 40)

    print(f"Questions evaluated: {len(results)}")

    print(f"Mean Recall@5: {mean_recall:.4f}")

    print(f"Hit Rate@5: {hit_rate:.4f}")

    print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    main()