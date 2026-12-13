
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import verified_retrieval as vr


def test_approved_resolution_is_indexed_and_retrieved(
    tmp_path, monkeypatch
):
    # Create a separate temporary database.
    db_path = tmp_path / "test_resolutions.db"

    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE verified_resolutions (
            resolution_id TEXT PRIMARY KEY,
            bug_id TEXT NOT NULL UNIQUE,
            root_cause TEXT NOT NULL,
            resolution TEXT NOT NULL,
            confirmed_fix TEXT NOT NULL,
            validation_notes TEXT NOT NULL,
            developer_name TEXT NOT NULL,
            developer_confirmed INTEGER NOT NULL,
            approval_status TEXT NOT NULL,
            content_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            approved_at TEXT,
            approved_by TEXT,
            index_status TEXT NOT NULL
        )
    """)

    conn.execute("""
        INSERT INTO verified_resolutions (
            resolution_id,
            bug_id,
            root_cause,
            resolution,
            confirmed_fix,
            validation_notes,
            developer_name,
            developer_confirmed,
            approval_status,
            content_hash,
            created_at,
            approved_at,
            approved_by,
            index_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        "RES-TEST-001",
        "BUG-TEST-001",
        "Authentication service accesses a null user object.",
        "Validate the user object before accessing its properties.",
        "Added a null check before user object dereferencing.",
        "Login tests passed for valid users and missing user objects.",
        "Test Developer",
        1,
        "approved",
        "test-content-hash-001",
        "2026-12-13T10:00:00",
        "2026-12-13T10:05:00",
        "Test Approver",
        "pending"
    ))
    
    # These records must never enter the verified index.
    conn.executemany("""
        INSERT INTO verified_resolutions (
            resolution_id, bug_id, root_cause, resolution,
            confirmed_fix, validation_notes, developer_name,
            developer_confirmed, approval_status, content_hash,
            created_at, approved_at, approved_by, index_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [
        (
            "RES-TEST-002", "BUG-TEST-002",
            "Pending test root cause.",
            "Pending test resolution.",
            "Pending test fix.",
            "Pending validation.",
            "Test Developer", 1, "pending",
            "test-hash-002", "2026-12-13T10:10:00",
            None, None, "pending"
        ),
        (
            "RES-TEST-003", "BUG-TEST-003",
            "Rejected test root cause.",
            "Rejected test resolution.",
            "Rejected test fix.",
            "Rejected validation.",
            "Test Developer", 1, "rejected",
            "test-hash-003", "2026-12-13T10:15:00",
            None, None, "pending"
        )
    ])

    conn.commit()
    conn.close()

    # Redirect database connections to the temporary database.
    @contextmanager
    def temporary_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    monkeypatch.setattr(
        vr, "get_connection", temporary_connection
    )

    # Redirect FAISS and metadata files to temporary storage.
    test_data_dir = tmp_path / "processed"

    monkeypatch.setattr(vr, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(
        vr, "INDEX_PATH", test_data_dir / "verified_fixes.faiss"
    )
    monkeypatch.setattr(
        vr,
        "METADATA_PATH",
        test_data_dir / "verified_fixes_metadata.json"
    )

    vr.load_verified_index.cache_clear()

    try:
        # Build the index from the approved resolution.
        build_result = vr.rebuild_verified_index()

        assert build_result["status"] == "success"
        assert build_result["indexed_count"] == 1

        # Search with a semantically similar description.
        results = vr.find_similar_verified_resolutions(
            (
                "Java login failure caused by a null pointer "
                "when authentication accesses a missing user. "
                "Check the user object before accessing its fields."
            ),
            top_k=5
        )

        assert len(results) >= 1
        assert results[0]["resolution_id"] == "RES-TEST-001"
        assert results[0]["source_type"] == "verified_resolution"
        assert results[0]["similarity_score"] > 0
        # A bug must not retrieve its own verified resolution.
        excluded_results = vr.find_similar_verified_resolutions(
            "NullPointerException during login",
            top_k=5,
            exclude_bug_id="BUG-TEST-001"
        )

        assert excluded_results == []

        # Only the approved resolution should be indexed.
        assert build_result["indexed_count"] == 1

        with temporary_connection() as connection:
            statuses = {
                row["resolution_id"]: row["index_status"]
                for row in connection.execute(
                    "SELECT resolution_id, index_status "
                    "FROM verified_resolutions"
                ).fetchall()
            }

        assert statuses["RES-TEST-001"] == "indexed"
        assert statuses["RES-TEST-002"] == "pending"
        assert statuses["RES-TEST-003"] == "pending"
        # Confirm the database indexing status was updated.
        with temporary_connection() as connection:
            row = connection.execute(
                """
                SELECT index_status
                FROM verified_resolutions
                WHERE resolution_id = ?
                """,
                ("RES-TEST-001",)
            ).fetchone()

        assert row["index_status"] == "indexed"

        print("Build result:", build_result)
        print("Retrieved resolution:", results[0]["resolution_id"])
        print("Similarity score:", results[0]["similarity_score"])
        print("Index status:", row["index_status"])

    finally:
        vr.load_verified_index.cache_clear()
