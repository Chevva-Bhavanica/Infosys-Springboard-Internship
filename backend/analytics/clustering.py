
from collections import Counter, defaultdict

from sklearn.cluster import DBSCAN

from retrieval import load_model


def cluster_bugs(records, eps=0.30, min_samples=2):
    """
    Group submitted and historical bugs using semantic embeddings.

    DBSCAN uses cosine distance to identify groups of similar
    bug descriptions. Records not assigned to a cluster are
    treated as noise and are not included in the cluster list.
    """

    valid_records = [
        record for record in records
        if str(record.get("search_text") or "").strip()
    ]

    if len(valid_records) < min_samples:
        return {
            "total_bugs_clustered": 0,
            "total_clusters": 0,
            "algorithm": "SentenceTransformer + DBSCAN (cosine)",
            "items": []
        }

    texts = [
        record["search_text"][:5000]
        for record in valid_records
    ]

    model = load_model()

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    model_clustering = DBSCAN(
        eps=eps,
        min_samples=min_samples,
        metric="cosine"
    )

    labels = model_clustering.fit_predict(embeddings)

    grouped = defaultdict(list)

    for record, label in zip(valid_records, labels):
        if label != -1:
            grouped[int(label)].append(record)

    items = []

    for cluster_id, cluster_records in sorted(grouped.items()):

        components = Counter(
            record.get("component", "Unknown")
            for record in cluster_records
            if record.get("component") != "Unknown"
        )

        exceptions = Counter(
            record.get("exception_type", "Unknown")
            for record in cluster_records
            if record.get("exception_type") != "Unknown"
        )

        sources = Counter(
            record.get("source", "Unknown")
            for record in cluster_records
        )

        if exceptions:
            label = exceptions.most_common(1)[0][0]
        elif components:
            label = components.most_common(1)[0][0]
        else:
            label = "Related bug reports"

        items.append({
            "cluster_id": f"CLUSTER-{cluster_id + 1:03d}",
            "label": label,
            "bug_count": len(cluster_records),
            "source_breakdown": dict(sources),
            "common_components": [
                name for name, _ in components.most_common(3)
            ],
            "common_exceptions": [
                name for name, _ in exceptions.most_common(3)
            ],
            "representative_bugs": [
                {
                    "bug_id": record.get("bug_id", ""),
                    "title": record.get("title", ""),
                    "source": record.get("source", ""),
                    "component": record.get("component", ""),
                    "exception_type": record.get(
                        "exception_type", "Unknown"
                    )
                }
                for record in cluster_records[:3]
            ]
        })

    return {
        "total_bugs_clustered": sum(
            len(group) for group in grouped.values()
        ),
        "total_clusters": len(items),
        "algorithm": "SentenceTransformer + DBSCAN (cosine)",
        "items": items
    }
