
from src.data_retrieval.semantic_search import semantic_search
from evaluation.test import test_cases



'''
evaluate the retrieval results with ground truth which come from original Q&As
'''
def evaluate_retrieval(top_k=5):

    precision_scores = []
    recall_scores = []
    reciprocal_ranks = []

    for case in test_cases:

        question = case["question"]
        relevant_sources = set(case["relevant_sources"])

        hits = semantic_search(question, top_k=top_k)

        retrieved_sources = [
            (hit["document_id"], hit["question_number"])
            for hit in hits
        ]

        retrieved_relevant = [
            source for source in retrieved_sources
            if source in relevant_sources
        ]

        precision = len(retrieved_relevant) / top_k

        recall = (
            len(set(retrieved_relevant)) / len(relevant_sources)
            if relevant_sources else 0
        )

        reciprocal_rank = 0

        for rank, source in enumerate(retrieved_sources, 1):
            if source in relevant_sources:
                reciprocal_rank = 1 / rank
                break

        precision_scores.append(precision)
        recall_scores.append(recall)
        reciprocal_ranks.append(reciprocal_rank)

        print("\n" + "=" * 65)
        print("Question:", question)
        print(f"Precision@{top_k}: {precision:.4f}")
        print(f"Recall@{top_k}: {recall:.4f}")
        print(f"MRR: {reciprocal_rank:.4f}")
        for i, hit in enumerate(hits):
            print(f"Rank {i+1} | Similarity: {hit['similarity']:.4f}")

    print("\n" + "=" * 65)
    print("OVERALL RETRIEVAL EVALUATION")

    print(
        f"Average Precision@{top_k}: "
        f"{sum(precision_scores) / len(precision_scores):.4f}"
    )

    print(
        f"Average Recall@{top_k}: "
        f"{sum(recall_scores) / len(recall_scores):.4f}"
    )

    print(
        f"Mean Reciprocal Rank: "
        f"{sum(reciprocal_ranks) / len(reciprocal_ranks):.4f}"
    )


if __name__ == "__main__":
    evaluate_retrieval(top_k=5)
