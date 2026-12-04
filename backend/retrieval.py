
import json
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

DB_PATH = DATA_DIR / "historical_bugs.db"
INDEX_PATH = DATA_DIR / "bug_chunks.faiss"
METADATA_PATH = DATA_DIR / "bug_metadata.json"

MODEL_NAME = "all-MiniLM-L6-v2"

# Generic words that should not count as meaningful overlap.
STOP_WORDS = {
    "the", "and", "for", "with", "from", "this", "that",
    "was", "were", "are", "has", "have", "had", "not",
    "when", "then", "than", "into", "during", "after",
    "before", "while", "where", "what", "which", "there",
    "their", "they", "them", "also", "been", "being",
    "java", "class", "method", "line", "file", "code",
    "error", "errors", "bug", "issue", "failed",
    "failure", "fails", "stack", "trace", "request",
    "application", "system", "service", "problem",
    "caused", "occurs", "occurred", "because",
    "get", "set", "process", "processing", "result",
    "value", "data", "object", "function", "called",
    "call", "using", "used", "work", "works",
    "user", "users", "logged", "started",
    "start", "end", "return", "returns", "returned",
    "check", "checks", "checked", "make", "made",
    "one", "two", "new", "old", "good", "bad"
}


@lru_cache(maxsize=1)
def load_model():
    return SentenceTransformer(MODEL_NAME)


@lru_cache(maxsize=1)
def load_index():
    if not INDEX_PATH.exists():
        raise FileNotFoundError("FAISS index not found.")

    index = faiss.read_index(str(INDEX_PATH))

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    if index.ntotal != len(metadata):
        raise ValueError("FAISS index and metadata mismatch.")

    return index, metadata


def meaningful_tokens(text, excluded_terms=None):
    """Extract informative terms for technical relevance checking."""

    text = str(text or "")

    # Split camelCase identifiers.
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)

    tokens = set(
        re.findall(r"[a-zA-Z][a-zA-Z0-9_]{2,}", text.lower())
    )

    excluded_terms = excluded_terms or set()

    return {
        token for token in tokens
        if token not in STOP_WORDS
        and token not in excluded_terms
        and len(token) >= 3
    }


def find_similar_bugs(query, top_k=5, context=None):

    if not query or not query.strip():
        return []

    index, metadata = load_index()
    model = load_model()

    context = context or {}

    excluded_terms = meaningful_tokens(
        context.get("project_name", "")
    )

    excluded_terms.update(
        meaningful_tokens(
            context.get("programming_language", "")
        )
    )

    query_terms = meaningful_tokens(query, excluded_terms)

    query_vector = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_vector = np.asarray(
        query_vector,
        dtype=np.float32
    )

    search_count = min(index.ntotal, max(50, top_k * 10))

    scores, indices = index.search(
        query_vector,
        search_count
    )

    candidates = {}

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        for score, idx in zip(scores[0], indices[0]):

            if idx < 0:
                continue

            item = metadata[int(idx)]

            bug_id = str(item["bug_id"])
            raw_score = float(score)

            chunk_text = str(item.get("chunk_text", ""))

            historical_terms = meaningful_tokens(chunk_text)

            overlap = query_terms.intersection(historical_terms)
            overlap_count = len(overlap)

            # Reject weak semantic matches with insufficient
            # technical overlap.
            if raw_score < 0.45 and overlap_count < 2:
                continue

            # Avoid using generic comments as standalone evidence.
            chunk_type = item.get("chunk_type", "")

            if chunk_type == "comments":
                if overlap_count < 3 and raw_score < 0.50:
                    continue

            row = conn.execute(
                """
                SELECT bug_id, summary, description,
                       project, component, severity,
                       status, issue_url, resolution
                FROM historical_bugs
                WHERE bug_id = ?
                LIMIT 1
                """,
                (bug_id,)
            ).fetchone()

            if row is None:
                continue

            # Prefer descriptions over general discussion comments.
            type_adjustment = {
                "description": 0.02,
                "comments": 0.0,
                "stack_trace": 0.02
            }.get(chunk_type, 0.0)

            adjusted_score = raw_score + type_adjustment

            candidate = {
                "historical_bug_id": bug_id,
                "summary": row["summary"] or "",
                "description": row["description"] or "",
                "project": row["project"] or item.get("project", ""),
                "component": row["component"] or item.get("component", ""),
                "severity": row["severity"] or "",
                "status": row["status"] or "",
                "issue_url": row["issue_url"] or "",
                "matched_chunk_type": chunk_type,
                "matched_chunk_text": chunk_text[:1500],
                "similarity_score": round(raw_score, 4),
                "technical_overlap": sorted(overlap),
                "technical_overlap_count": overlap_count,
                "adjusted_score": adjusted_score,
                "resolution": row["resolution"] or ""
            }

            existing = candidates.get(bug_id)

            if (
                existing is None
                or adjusted_score > existing["adjusted_score"]
            ):
                candidates[bug_id] = candidate

    finally:
        conn.close()

    ranked = sorted(
        candidates.values(),
        key=lambda x: (
            x["adjusted_score"],
            x["technical_overlap_count"]
        ),
        reverse=True
    )

    return ranked[:top_k]
