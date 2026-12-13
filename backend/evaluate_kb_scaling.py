
import json
import sqlite3
import tempfile
import time
import statistics
from pathlib import Path

import faiss
import numpy as np

import retrieval


QUERY = (
    "NullPointerException in Java authentication "
    "login service failure stack trace"
)

SIZES = [404, 1000, 5000, 10000]
WARMUP_RUNS = 3
MEASURED_RUNS = 20
DIMENSION = 384

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

ORIGINAL_INDEX_PATH = retrieval.INDEX_PATH
ORIGINAL_METADATA_PATH = retrieval.METADATA_PATH
ORIGINAL_DB_PATH = retrieval.DB_PATH


def create_synthetic_dataset(size, directory, model):
    """Create an isolated synthetic FAISS index and SQLite database."""

    index_path = directory / "synthetic.faiss"
    metadata_path = directory / "metadata.json"
    db_path = directory / "synthetic.db"

    rng = np.random.default_rng(42)

    base_vector = model.encode(
        [QUERY],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0].astype(np.float32)

    vectors = np.tile(base_vector, (size, 1))
    vectors += rng.normal(
        0, 0.01, (size, DIMENSION)
    ).astype(np.float32)

    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(DIMENSION)
    index.add(vectors)

    faiss.write_index(index, str(index_path))

    metadata = []

    for i in range(size):
        bug_id = f"SYN-{i:06d}"

        metadata.append({
            "bug_id": bug_id,
            "chunk_type": "description",
            "chunk_text": (
                "Java NullPointerException authentication "
                "login service failure stack trace"
            ),
            "project": "SyntheticProject",
            "component": "Authentication"
        })

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f)

    conn = sqlite3.connect(db_path)

    conn.execute("""
        CREATE TABLE historical_bugs (
            bug_id TEXT PRIMARY KEY,
            summary TEXT,
            description TEXT,
            project TEXT,
            component TEXT,
            severity TEXT,
            status TEXT,
            issue_url TEXT,
            resolution TEXT
        )
    """)

    rows = [
        (
            f"SYN-{i:06d}",
            "Synthetic login NullPointerException",
            "Authentication service login failure",
            "SyntheticProject",
            "Authentication",
            "High",
            "Open",
            "",
            ""
        )
        for i in range(size)
    ]

    conn.executemany("""
        INSERT INTO historical_bugs (
            bug_id, summary, description, project,
            component, severity, status, issue_url, resolution
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, rows)

    conn.commit()
    conn.close()

    return index_path, metadata_path, db_path


def benchmark(size, synthetic_directory, model):
    if size == 404:
        print("\nUsing actual 404-vector historical index.")

        retrieval.INDEX_PATH = ORIGINAL_INDEX_PATH
        retrieval.METADATA_PATH = ORIGINAL_METADATA_PATH
        retrieval.DB_PATH = ORIGINAL_DB_PATH

    else:
        print(f"\nCreating isolated synthetic dataset: {size} vectors")

        index_path, metadata_path, db_path = create_synthetic_dataset(
            size, synthetic_directory, model
        )

        retrieval.INDEX_PATH = index_path
        retrieval.METADATA_PATH = metadata_path
        retrieval.DB_PATH = db_path

    retrieval.load_index.cache_clear()

    # Load the index before measuring query latency.
    index, metadata = retrieval.load_index()

    print("Index vectors:", index.ntotal)
    print("Metadata records:", len(metadata))

    # Warm-up runs are excluded from measurements.
    for _ in range(WARMUP_RUNS):
        retrieval.find_similar_bugs(QUERY, top_k=5)

    timings = []

    for _ in range(MEASURED_RUNS):
        start = time.perf_counter()

        results = retrieval.find_similar_bugs(
            QUERY,
            top_k=5
        )

        elapsed = (time.perf_counter() - start) * 1000
        timings.append(elapsed)

    print("Measured runs:", len(timings))
    print("Returned results:", len(results))
    print(f"Mean latency:   {statistics.mean(timings):.2f} ms")
    print(f"Median latency: {statistics.median(timings):.2f} ms")
    print(f"P95 latency:    {np.percentile(timings, 95):.2f} ms")
    print(f"Minimum:        {min(timings):.2f} ms")
    print(f"Maximum:        {max(timings):.2f} ms")


def main():
    print("\nKNOWLEDGE BASE SCALING PERFORMANCE EVALUATION")
    print("=" * 65)

    print("Loading embedding model...")
    model = retrieval.load_model()

    print("Model:", retrieval.MODEL_NAME)
    print("Embedding dimensions:", DIMENSION)
    print("Warm-up runs:", WARMUP_RUNS)
    print("Measured runs:", MEASURED_RUNS)

    with tempfile.TemporaryDirectory() as temp:
        temp_root = Path(temp)

        try:
            for size in SIZES:
                directory = temp_root / str(size)
                directory.mkdir(exist_ok=True)

                print("\n" + "-" * 65)
                print(f"KNOWLEDGE BASE SIZE: {size}")

                benchmark(size, directory, model)

        finally:
            # Restore the original production paths.
            retrieval.INDEX_PATH = ORIGINAL_INDEX_PATH
            retrieval.METADATA_PATH = ORIGINAL_METADATA_PATH
            retrieval.DB_PATH = ORIGINAL_DB_PATH
            retrieval.load_index.cache_clear()

    print("\n" + "=" * 65)
    print("KNOWLEDGE BASE SCALING EVALUATION COMPLETED.")
    print("Production database and index were not modified.")


if __name__ == "__main__":
    main()
