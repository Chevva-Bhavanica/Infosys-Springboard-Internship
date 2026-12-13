
import time
import statistics

from retrieval import find_similar_bugs, load_model

# Manually reviewed query-to-relevant-bug mappings.
# Each query describes one known historical defect.

BENCHMARK = [
    {
        "query": "Eclipse GUI freezes and CPU usage reaches 100 percent when cancelling C++ rename refactoring",
        "relevant_ids": {"102123"}
    },
    {
        "query": "Managed build project creation wizard displays a persistent UI error due to missing plugin icon",
        "relevant_ids": {"105466"}
    },
    {
        "query": "GCC linker undefined vtable references should produce source code error markers",
        "relevant_ids": {"32029"}
    },
    {
        "query": "Terminal reader thread disconnect and reconnect handling causes pipe and thread termination problems",
        "relevant_ids": {"348709"}
    },
    {
        "query": "CDT needs a change function signature refactoring that updates C and header files and callers",
        "relevant_ids": {"352803"}
    },
    {
        "query": "C++ parser reports syntax errors for lambda init capture using std move",
        "relevant_ids": {"507521"}
    },
    {
        "query": "PresentationReconcilerCPP should receive language server query results through notifications instead of direct calls",
        "relevant_ids": {"558592"}
    },
    {
        "query": "Exporting deployable Eclipse features removes shared library file permissions",
        "relevant_ids": {"69211"}
    }
]


def evaluate_quality():
    recall_values = []
    reciprocal_ranks = []

    print("\nRAG RETRIEVAL QUALITY EVALUATION")
    print("=" * 75)

    for number, item in enumerate(BENCHMARK, start=1):
        results = find_similar_bugs(
            item["query"],
            top_k=5
        )

        retrieved_ids = [
            str(result["historical_bug_id"])
            for result in results
        ]

        relevant_ids = item["relevant_ids"]

        relevant_found = len(
            set(retrieved_ids).intersection(relevant_ids)
        )

        recall = relevant_found / len(relevant_ids)
        recall_values.append(recall)

        reciprocal_rank = 0.0

        for rank, bug_id in enumerate(retrieved_ids, start=1):
            if bug_id in relevant_ids:
                reciprocal_rank = 1.0 / rank
                break

        reciprocal_ranks.append(reciprocal_rank)

        print(f"\nQuery {number}: {item['query']}")
        print("Expected relevant IDs:", sorted(relevant_ids))
        print("Retrieved IDs:", retrieved_ids)
        print("Recall@5:", round(recall, 4))
        print("Reciprocal Rank:", round(reciprocal_rank, 4))

    recall_at_5 = statistics.mean(recall_values)
    mrr = statistics.mean(reciprocal_ranks)

    print("\n" + "=" * 75)
    print("OVERALL RETRIEVAL METRICS")
    print("=" * 75)
    print("Queries evaluated:", len(BENCHMARK))
    print("Recall@5:", round(recall_at_5, 4))
    print("MRR:", round(mrr, 4))


def evaluate_latency():
    print("\nRAG RETRIEVAL LATENCY EVALUATION")
    print("=" * 75)

    # Load model before timing to exclude initial model loading.
    load_model()

    timings = []

    for item in BENCHMARK:
        # Warm-up call
        find_similar_bugs(item["query"], top_k=5)

        # Three measured retrieval calls per query.
        for _ in range(3):
            start = time.perf_counter()

            find_similar_bugs(
                item["query"],
                top_k=5
            )

            elapsed = time.perf_counter() - start
            timings.append(elapsed * 1000)

    ordered = sorted(timings)

    p95_index = max(
        0,
        int(0.95 * len(ordered) + 0.999999) - 1
    )

    print("Measured retrieval calls:", len(timings))
    print("Mean latency (ms):", round(statistics.mean(timings), 2))
    print("Median latency (ms):", round(statistics.median(timings), 2))
    print("P95 latency (ms):", round(ordered[p95_index], 2))
    print("Minimum latency (ms):", round(min(timings), 2))
    print("Maximum latency (ms):", round(max(timings), 2))


if __name__ == "__main__":
    evaluate_quality()
    evaluate_latency()
