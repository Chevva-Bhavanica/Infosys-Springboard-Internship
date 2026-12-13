
import sqlite3

import faiss
import numpy as np
import pytest

import retrieval


QUERY = "NullPointerException authentication LoginService"


class FakeModel:
    """Deterministic model for isolated retrieval tests."""

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    ):
        return np.array([[1.0, 0.0]], dtype=np.float32)


def make_metadata():
    return [
        {
            "bug_id": "ECLIPSE-1001",
            "chunk_type": "description",
            "chunk_text": (
                "NullPointerException authentication "
                "LoginService failure"
            ),
            "project": "Eclipse",
            "component": "Authentication"
        },
        {
            "bug_id": "ECLIPSE-1001",
            "chunk_type": "comments",
            "chunk_text": (
                "NullPointerException authentication "
                "LoginService discussion"
            ),
            "project": "Eclipse",
            "component": "Authentication"
        },
        {
            "bug_id": "ECLIPSE-1002",
            "chunk_type": "stack_trace",
            "chunk_text": (
                "NullPointerException authentication "
                "LoginService stack trace"
            ),
            "project": "Eclipse",
            "component": "Authentication"
        },
        {
            "bug_id": "ECLIPSE-1003",
            "chunk_type": "description",
            "chunk_text": (
                "Database connection timeout "
                "during transaction processing"
            ),
            "project": "Eclipse",
            "component": "Database"
        }
    ]


def make_index():
    index = faiss.IndexFlatIP(2)

    vectors = np.array(
        [
            [0.98, 0.198997],
            [0.90, 0.435890],
            [0.95, 0.312250],
            [0.40, 0.916515]
        ],
        dtype=np.float32
    )

    faiss.normalize_L2(vectors)
    index.add(vectors)

    return index


@pytest.fixture
def retrieval_environment(tmp_path, monkeypatch):
    """Create an isolated FAISS index and SQLite database."""

    db_path = tmp_path / "historical_test.db"

    connection = sqlite3.connect(db_path)

    connection.execute("""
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

    records = [
        (
            "ECLIPSE-1001",
            "NullPointerException in login",
            "Authentication fails when user object is null.",
            "Eclipse",
            "Authentication",
            "High",
            "Resolved",
            "",
            "Initialize the user object."
        ),
        (
            "ECLIPSE-1002",
            "Login authentication exception",
            "NullPointerException in LoginService.",
            "Eclipse",
            "Authentication",
            "High",
            "Resolved",
            "",
            "Validate the user object."
        ),
        (
            "ECLIPSE-1003",
            "Database connection timeout",
            "Database transaction connection timeout.",
            "Eclipse",
            "Database",
            "Medium",
            "Resolved",
            "",
            ""
        )
    ]

    connection.executemany(
        """
        INSERT INTO historical_bugs
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        records
    )

    connection.commit()
    connection.close()

    index = make_index()
    metadata = make_metadata()

    monkeypatch.setattr(retrieval, "DB_PATH", db_path)
    monkeypatch.setattr(
        retrieval,
        "load_index",
        lambda: (index, metadata)
    )
    monkeypatch.setattr(
        retrieval,
        "load_model",
        lambda: FakeModel()
    )

    return index, metadata, db_path


def test_historical_relevant_bug_retrieval(
    retrieval_environment
):
    results = retrieval.find_similar_bugs(
        QUERY,
        top_k=5
    )

    assert len(results) >= 1

    assert results[0]["historical_bug_id"] == "ECLIPSE-1001"

    assert results[0]["similarity_score"] > 0

    assert "authentication" in (
        results[0]["technical_overlap"]
    )

    assert results[0]["summary"]


def test_historical_top_k_ranking(
    retrieval_environment
):
    results = retrieval.find_similar_bugs(
        QUERY,
        top_k=2
    )

    assert len(results) == 2

    assert results[0]["adjusted_score"] >= (
        results[1]["adjusted_score"]
    )

    assert results[0]["historical_bug_id"] == "ECLIPSE-1001"


def test_duplicate_chunks_are_deduplicated(
    retrieval_environment
):
    results = retrieval.find_similar_bugs(
        QUERY,
        top_k=5
    )

    bug_ids = [
        item["historical_bug_id"]
        for item in results
    ]

    assert len(bug_ids) == len(set(bug_ids))

    assert bug_ids.count("ECLIPSE-1001") == 1


def test_low_relevance_results_are_filtered(
    retrieval_environment
):
    results = retrieval.find_similar_bugs(
        "completely unrelated payment gateway issue",
        top_k=5
    )

    assert all(
        item["historical_bug_id"] != "ECLIPSE-1003"
        for item in results
    )


def test_empty_query_returns_empty_results(
    monkeypatch
):
    def unexpected_load():
        raise AssertionError(
            "Index should not load for an empty query."
        )

    monkeypatch.setattr(
        retrieval,
        "load_index",
        unexpected_load
    )

    assert retrieval.find_similar_bugs("") == []
    assert retrieval.find_similar_bugs("   ") == []


def test_missing_historical_database_record_is_skipped(
    retrieval_environment
):
    index, metadata, db_path = retrieval_environment

    metadata.append({
        "bug_id": "ECLIPSE-MISSING",
        "chunk_type": "description",
        "chunk_text": (
            "NullPointerException authentication "
            "LoginService missing database record"
        )
    })

    vectors = np.array(
        [[0.99, 0.141067]],
        dtype=np.float32
    )
    faiss.normalize_L2(vectors)
    index.add(vectors)

    results = retrieval.find_similar_bugs(
        QUERY,
        top_k=5
    )

    result_ids = [
        item["historical_bug_id"]
        for item in results
    ]

    assert "ECLIPSE-MISSING" not in result_ids
