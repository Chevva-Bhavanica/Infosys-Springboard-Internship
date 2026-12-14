
import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("BUG_DB_PATH", str(BASE_DIR / "bug_reports.db")))


@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()



def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bug_reports (
                bug_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                project_name TEXT,
                programming_language TEXT,
                severity TEXT NOT NULL,
                description TEXT NOT NULL,
                stack_trace TEXT,
                error_logs TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bug_id TEXT NOT NULL,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                sha256 TEXT NOT NULL,
                FOREIGN KEY (bug_id)
                    REFERENCES bug_reports(bug_id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS triage_results (
                bug_id TEXT PRIMARY KEY,
                result_json TEXT NOT NULL,
                status TEXT NOT NULL,
                error TEXT,
                analyzed_at TEXT NOT NULL,
                FOREIGN KEY (bug_id)
                    REFERENCES bug_reports(bug_id)
                    ON DELETE CASCADE
            )
        """)

        # Store combined output from all agents
        conn.execute("""
            CREATE TABLE IF NOT EXISTS agent_contexts (
                bug_id TEXT PRIMARY KEY,
                context_json TEXT NOT NULL,
                status TEXT NOT NULL,
                error TEXT,
                analyzed_at TEXT NOT NULL,
                FOREIGN KEY (bug_id)
                    REFERENCES bug_reports(bug_id)
                    ON DELETE CASCADE
            )
        """)

        # Store developer-confirmed bug resolutions separately
        conn.execute("""
            CREATE TABLE IF NOT EXISTS verified_resolutions (
                resolution_id TEXT PRIMARY KEY,
                bug_id TEXT NOT NULL UNIQUE,
                root_cause TEXT NOT NULL,
                resolution TEXT NOT NULL,
                confirmed_fix TEXT NOT NULL,
                validation_notes TEXT NOT NULL,
                developer_name TEXT NOT NULL,
                developer_confirmed INTEGER NOT NULL
                    CHECK (developer_confirmed IN (0, 1)),
                approval_status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (
                        approval_status IN (
                            'pending',
                            'approved',
                            'rejected'
                        )
                    ),
                content_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                approved_at TEXT,
                index_status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (
                        index_status IN (
                            'pending',
                            'indexed',
                            'failed'
                        )
                    ),
                FOREIGN KEY (bug_id)
                    REFERENCES bug_reports(bug_id)
                    ON DELETE CASCADE
            )
        """)
        # M4.2 - Safely migrate audit fields
        existing_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(verified_resolutions)"
            ).fetchall()
        }

        audit_columns = {
            "approved_by": "TEXT",
            "rejected_by": "TEXT",
            "rejection_reason": "TEXT",
            "rejected_at": "TEXT",
        }

        for column_name, column_type in audit_columns.items():
            if column_name not in existing_columns:
                conn.execute(
                    f"""
                    ALTER TABLE verified_resolutions
                    ADD COLUMN {column_name} {column_type}
                    """
                )
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_verified_resolution_status
            ON verified_resolutions(approval_status, created_at)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_verified_resolution_index
            ON verified_resolutions(index_status)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_verified_resolution_hash
            ON verified_resolutions(content_hash)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_submitted_bug_created
            ON bug_reports(created_at)
        """)

    print("Submission database initialized successfully.")
