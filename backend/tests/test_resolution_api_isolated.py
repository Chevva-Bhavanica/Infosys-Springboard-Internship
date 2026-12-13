
import sqlite3
import pytest
from fastapi.testclient import TestClient

import routes.resolutions as resolution_routes
from main import app


@pytest.fixture
def isolated_api(tmp_path, monkeypatch):
    db_path = tmp_path / "test_resolutions.db"

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    conn.executescript("""
        CREATE TABLE bug_reports (
            bug_id TEXT PRIMARY KEY
        );

        CREATE TABLE verified_resolutions (
            resolution_id TEXT PRIMARY KEY,
            bug_id TEXT NOT NULL UNIQUE,
            root_cause TEXT NOT NULL,
            resolution TEXT NOT NULL,
            confirmed_fix TEXT NOT NULL,
            validation_notes TEXT NOT NULL,
            developer_name TEXT NOT NULL,
            developer_confirmed INTEGER NOT NULL,
            approval_status TEXT NOT NULL DEFAULT 'pending',
            content_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            approved_at TEXT,
            index_status TEXT NOT NULL DEFAULT 'pending',
            approved_by TEXT,
            rejected_by TEXT,
            rejection_reason TEXT,
            rejected_at TEXT
        );

        INSERT INTO bug_reports (bug_id)
        VALUES ('BUG-TEST-001'), ('BUG-TEST-002'), ('BUG-TEST-003');
    """)
    conn.commit()
    conn.close()

    def test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(
        resolution_routes,
        "get_connection",
        test_connection
    )

    rebuild_calls = []

    def fake_rebuild():
        rebuild_calls.append(True)

        connection = test_connection()
        connection.execute("""
            UPDATE verified_resolutions
            SET index_status = 'indexed'
            WHERE approval_status = 'approved'
              AND developer_confirmed = 1
        """)
        connection.commit()
        connection.close()

        return {
            "status": "success",
            "indexed_count": len(rebuild_calls)
        }

    monkeypatch.setattr(
        resolution_routes,
        "rebuild_verified_index",
        fake_rebuild
    )

    return TestClient(app), test_connection, rebuild_calls


def payload(bug_id):
    return {
        "bug_id": bug_id,
        "root_cause": "Confirmed root cause for isolated API testing",
        "resolution": "Applied and tested correction",
        "confirmed_fix": "Updated the affected logic and verified expected behavior",
        "validation_notes": "Unit tests passed and regression checks completed",
        "developer_name": "Isolated Test Developer",
        "developer_confirmed": True
    }


def test_duplicate_submission(isolated_api):
    client, _, _ = isolated_api

    first = client.post(
        "/api/resolutions",
        json=payload("BUG-TEST-001")
    )
    second = client.post(
        "/api/resolutions",
        json=payload("BUG-TEST-001")
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_approval_and_index_trigger(isolated_api):
    client, connection, rebuild_calls = isolated_api

    created = client.post(
        "/api/resolutions",
        json=payload("BUG-TEST-002")
    )
    assert created.status_code == 201

    resolution_id = created.json()["resolution_id"]

    approved = client.post(
        f"/api/resolutions/{resolution_id}/approve",
        json={"approved_by": "Test Reviewer"}
    )

    assert approved.status_code == 200
    assert approved.json()["approval_status"] == "approved"
    assert approved.json()["index_status"] == "indexed"
    assert len(rebuild_calls) == 1

    conn = connection()
    row = conn.execute("""
        SELECT approved_by, approved_at
        FROM verified_resolutions
        WHERE resolution_id = ?
    """, (resolution_id,)).fetchone()
    conn.close()

    assert row["approved_by"] == "Test Reviewer"
    assert row["approved_at"] is not None


def test_rejection_audit(isolated_api):
    client, connection, rebuild_calls = isolated_api

    created = client.post(
        "/api/resolutions",
        json=payload("BUG-TEST-003")
    )
    assert created.status_code == 201

    resolution_id = created.json()["resolution_id"]

    rejected = client.post(
        f"/api/resolutions/{resolution_id}/reject",
        json={
            "rejected_by": "Test Reviewer",
            "rejection_reason": "Insufficient validation evidence"
        }
    )

    assert rejected.status_code == 200
    assert rejected.json()["approval_status"] == "rejected"

    conn = connection()
    row = conn.execute("""
        SELECT rejected_by, rejection_reason, rejected_at, index_status
        FROM verified_resolutions
        WHERE resolution_id = ?
    """, (resolution_id,)).fetchone()
    conn.close()

    assert row["rejected_by"] == "Test Reviewer"
    assert row["rejection_reason"] == "Insufficient validation evidence"
    assert row["rejected_at"] is not None
    assert row["index_status"] == "pending"
    assert len(rebuild_calls) == 0
