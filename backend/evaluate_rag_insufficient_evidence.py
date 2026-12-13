
from retrieval import find_similar_bugs

TEST_QUERIES = [
    "Medical diagnosis of bacterial pneumonia using chest X-ray images",
    "Cryptocurrency wallet transaction confirmation on blockchain",
    "Weather forecasting using satellite cloud imagery",
    "Online shopping cart payment gateway integration"
]


def main():
    print("\nINSUFFICIENT EVIDENCE EVALUATION")
    print("=" * 75)

    for number, query in enumerate(TEST_QUERIES, start=1):
        results = find_similar_bugs(query, top_k=5)

        print(f"\nQuery {number}: {query}")
        print("Retrieved count:", len(results))
        print(
            "Retrieved IDs:",
            [item["historical_bug_id"] for item in results]
        )

        if not results:
            print("Result: No historical evidence returned.")
        else:
            print("Result: Candidates returned; relevance needs review.")

    print("\nEvaluation completed.")


if __name__ == "__main__":
    main()
