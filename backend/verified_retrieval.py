
import json
import os
import tempfile
from functools import lru_cache
from pathlib import Path

import faiss
import numpy as np

from app_database import get_connection
from retrieval import load_model


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

INDEX_PATH = DATA_DIR / "verified_fixes.faiss"
METADATA_PATH = DATA_DIR / "verified_fixes_metadata.json"

MODEL_NAME = "all-MiniLM-L6-v2"


def _build_resolution_text(row):
    """Build searchable text from a confirmed resolution."""

    return "\n".join([
        f"Bug ID: {row['bug_id']}",
        f"Root cause: {row['root_cause']}",
        f"Resolution: {row['resolution']}",
        f"Confirmed fix: {row['confirmed_fix']}",
        f"Validation: {row['validation_notes']}",
    ])


def _approved_resolutions():
    """Fetch only approved, developer-confirmed resolutions."""

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                resolution_id,
                bug_id,
                root_cause,
                resolution,
                confirmed_fix,
                validation_notes,
                developer_name,
                approved_by,
                approved_at,
                content_hash
            FROM verified_resolutions
            WHERE approval_status = 'approved'
              AND developer_confirmed = 1
            ORDER BY created_at ASC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def rebuild_verified_index():
    """
    Rebuild the separate verified-fix index.
    The historical FAISS index is never modified.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    rows = _approved_resolutions()

    if not rows:
        empty_index = faiss.IndexFlatIP(384)

        faiss.write_index(
            empty_index,
            str(INDEX_PATH)
        )

        temp_metadata = METADATA_PATH.with_suffix(".json.tmp")
        temp_metadata.write_text("[]", encoding="utf-8")

        os.replace(temp_metadata, METADATA_PATH)

        with get_connection() as conn:
            conn.execute(
                """
                UPDATE verified_resolutions
                SET index_status = 'indexed'
                WHERE approval_status = 'approved'
                  AND developer_confirmed = 1
                """
            )

        load_verified_index.cache_clear()

        return {
            "indexed_count": 0,
            "status": "empty",
            "message": "No approved resolutions are available."
        }

    texts = [
        _build_resolution_text(row)
        for row in rows
    ]

    model = load_model()

    vectors = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    vectors = np.asarray(vectors, dtype=np.float32)

    if vectors.ndim != 2 or vectors.shape[0] != len(rows):
        raise ValueError("Invalid embedding matrix.")

    dimension = vectors.shape[1]

    index = faiss.IndexFlatIP(dimension)
    index.add(vectors)

    metadata = []

    for row in rows:
        metadata.append({
            "resolution_id": row["resolution_id"],
            "bug_id": row["bug_id"],
            "root_cause": row["root_cause"],
            "resolution": row["resolution"],
            "confirmed_fix": row["confirmed_fix"],
            "validation_notes": row["validation_notes"],
            "developer_name": row["developer_name"],
            "approved_by": row["approved_by"],
            "approved_at": row["approved_at"],
            "content_hash": row["content_hash"]
        })

    temp_index = INDEX_PATH.with_suffix(".faiss.tmp")
    temp_metadata = METADATA_PATH.with_suffix(".json.tmp")

    try:
        faiss.write_index(index, str(temp_index))

        temp_metadata.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        check_index = faiss.read_index(str(temp_index))
        check_metadata = json.loads(
            temp_metadata.read_text(encoding="utf-8")
        )

        if check_index.ntotal != len(check_metadata):
            raise ValueError(
                "Verified index and metadata counts do not match."
            )

        os.replace(temp_index, INDEX_PATH)
        os.replace(temp_metadata, METADATA_PATH)

    finally:
        if temp_index.exists():
            temp_index.unlink()

        if temp_metadata.exists():
            temp_metadata.unlink()

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE verified_resolutions
            SET index_status = 'indexed'
            WHERE approval_status = 'approved'
              AND developer_confirmed = 1
            """
        )

    load_verified_index.cache_clear()

    return {
        "indexed_count": index.ntotal,
        "status": "success",
        "dimension": dimension,
        "message": "Verified-fix index rebuilt successfully."
    }


@lru_cache(maxsize=1)
def load_verified_index():
    """Load and validate the separate verified-fix index."""

    if not INDEX_PATH.exists():
        raise FileNotFoundError(
            "Verified-fix FAISS index does not exist."
        )

    if not METADATA_PATH.exists():
        raise FileNotFoundError(
            "Verified-fix metadata does not exist."
        )

    index = faiss.read_index(str(INDEX_PATH))

    metadata = json.loads(
        METADATA_PATH.read_text(encoding="utf-8")
    )

    if index.ntotal != len(metadata):
        raise ValueError(
            "Verified-fix index and metadata counts do not match."
        )

    return index, metadata


def find_similar_verified_resolutions(
    query,
    top_k=5,
    exclude_bug_id=None
):
    """
    Retrieve similar approved and indexed developer-confirmed fixes.
    """

    if not query or not query.strip():
        return []

    index, metadata = load_verified_index()

    if index.ntotal == 0:
        return []

    model = load_model()

    query_vector = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_vector = np.asarray(
        query_vector,
        dtype=np.float32
    )

    scores, indices = index.search(
        query_vector,
        index.ntotal
    )

    results = []

    for score, position in zip(
        scores[0],
        indices[0]
    ):
        if position < 0:
            continue

        item = metadata[int(position)]

        if (
            exclude_bug_id
            and item["bug_id"] == exclude_bug_id
        ):
            continue

        # Recheck current database eligibility.
        with get_connection() as conn:
            current = conn.execute(
                """
                SELECT resolution_id
                FROM verified_resolutions
                WHERE resolution_id = ?
                  AND approval_status = 'approved'
                  AND developer_confirmed = 1
                  AND index_status = 'indexed'
                """,
                (item["resolution_id"],)
            ).fetchone()

        if not current:
            continue

        results.append({
            **item,
            "similarity_score": round(
                float(score), 4
            ),
            "source_type": "verified_resolution"
        })

        if len(results) >= top_k:
            break

    return results
