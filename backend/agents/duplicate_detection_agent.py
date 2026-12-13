
import json
import os
import re
from typing import Any, Dict, List, Optional

import numpy as np

from app_database import get_connection
from retrieval import find_similar_bugs, load_model


AGENT_VERSION = "duplicate-detection-v1"

# Initial thresholds. We will calibrate these using test cases.
DUPLICATE_THRESHOLD = float(
    os.getenv("DUPLICATE_THRESHOLD", "0.82")
)

RELATED_THRESHOLD = float(
    os.getenv("RELATED_THRESHOLD", "0.62")
)


def prepare_bug_text(bug: Dict[str, Any]) -> str:
    """Build searchable text from a submitted bug report."""

    fields = [
        bug.get("title", ""),
        bug.get("project_name", ""),
        bug.get("programming_language", ""),
        bug.get("description", ""),
        bug.get("stack_trace", ""),
        bug.get("error_logs", ""),
    ]

    return "\n".join(
        str(value).strip()
        for value in fields
        if value
    )


def extract_exception(text: str) -> Optional[str]:
    """Extract a recognizable exception or error name."""

    if not text:
        return None

    match = re.search(
        r"\b(?:[A-Za-z_][A-Za-z0-9_.]*(?:Exception|Error|Fault))\b",
        text
    )

    return match.group(0) if match else None


def extract_root_cause(context: Dict[str, Any]) -> Optional[str]:
    """Extract a previous submitted bug's root-cause summary."""

    root_cause = context.get("root_cause")

    if not isinstance(root_cause, dict):
        return None

    hypotheses = root_cause.get("hypotheses", [])

    if hypotheses:
        first = hypotheses[0]

        if isinstance(first, dict):
            return first.get("hypothesis")

    return root_cause.get("analysis_summary") or None


def classify_score(score: float) -> Optional[str]:
    """Classify a cosine similarity score."""

    if score >= DUPLICATE_THRESHOLD:
        return "likely_duplicate"

    if score >= RELATED_THRESHOLD:
        return "related_issue"

    return None


def build_explanation(
    score: float,
    current_exception: Optional[str],
    matched_exception: Optional[str],
    match_type: str
) -> str:

    reasons = [
        f"Semantic similarity score: {score:.3f}."
    ]

    if (
        current_exception
        and matched_exception
        and current_exception.lower() == matched_exception.lower()
    ):
        reasons.append(
            f"Both reports contain {current_exception}."
        )

    if match_type == "historical":
        reasons.append(
            "Match retrieved from the historical bug knowledge base."
        )
    elif match_type == "verified_resolution":
        reasons.append(
            "Match retrieved from an approved, developer-confirmed "
            "resolution in the verified knowledge base."
        )
    else:
        reasons.append(
            "Match found among previously submitted bug reports."
        )

    return " ".join(reasons)


def get_submitted_bug_matches(
    current_bug: Dict[str, Any],
    current_bug_id: str,
    top_k: int
) -> List[Dict[str, Any]]:
    """Compare the current report against previously submitted reports."""

    current_text = prepare_bug_text(current_bug)

    if not current_text.strip():
        return []

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM bug_reports
            WHERE bug_id != ?
            ORDER BY created_at DESC
            """,
            (current_bug_id,)
        ).fetchall()

        context_rows = conn.execute(
            """
            SELECT bug_id, context_json
            FROM agent_contexts
            """
        ).fetchall()

    if not rows:
        return []

    context_map = {}

    for row in context_rows:
        try:
            context_map[row["bug_id"]] = json.loads(
                row["context_json"]
            )
        except (json.JSONDecodeError, TypeError):
            context_map[row["bug_id"]] = {}

    candidate_texts = [
        prepare_bug_text(dict(row))
        for row in rows
    ]

    valid_candidates = [
        (row, text)
        for row, text in zip(rows, candidate_texts)
        if text.strip()
    ]

    if not valid_candidates:
        return []

    model = load_model()

    texts = [current_text] + [
        text for _, text in valid_candidates
    ]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    current_embedding = embeddings[0]

    candidates = []

    for index, (row, candidate_text) in enumerate(valid_candidates):

        score = float(
            np.dot(current_embedding, embeddings[index + 1])
        )

        # Normalized cosine similarity must remain in [0, 1]
        score = max(0.0, min(1.0, score))

        classification = classify_score(score)

        if not classification:
            continue

        candidate = dict(row)

        context = context_map.get(
            candidate["bug_id"],
            {}
        )

        log_data = context.get("log_analysis") or {}

        matched_exception = log_data.get("exception_type")

        if not matched_exception:
            matched_exception = extract_exception(
                candidate_text
            )

        current_exception = extract_exception(
            current_text
        )

        candidates.append({
            "matching_bug_id": candidate["bug_id"],
            "match_type": "submitted",
            "summary": candidate.get("title", ""),
            "project": candidate.get("project_name", ""),
            "component": (
                (context.get("triage") or {}).get(
                    "affected_component", ""
                )
            ),
            "exception_type": matched_exception,
            "error_message": log_data.get("error_message"),
            "similarity_score": round(score, 4),
            "match_classification": classification,
            "root_cause": extract_root_cause(context),
            "resolution_summary": None,
            "match_explanation": build_explanation(
                score,
                current_exception,
                matched_exception,
                "submitted"
            )
        })

    candidates.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return candidates[:top_k]


def get_historical_matches(
    bug: Dict[str, Any],
    top_k: int
) -> List[Dict[str, Any]]:
    """Retrieve and enrich matches from the historical FAISS index."""

    query = prepare_bug_text(bug)

    if not query.strip():
        return []

    retrieved = find_similar_bugs(
        query,
        top_k=top_k,
        context={
            "project_name": bug.get("project_name", ""),
            "programming_language": bug.get(
                "programming_language", ""
            ),
            "title": bug.get("title", ""),
            "description": bug.get("description", "")
        }
    )

    matches = []

    current_exception = extract_exception(query)

    for item in retrieved:

        score = max(
            0.0,
            min(1.0, float(item.get("similarity_score", 0.0)))
        )

        classification = classify_score(score)

        if not classification:
            continue

        historical_id = item.get("historical_bug_id")

        resolution = None

        # Fetch the actual resolution field from the database.
        with get_connection() as conn:
            historical_row = conn.execute(
                """
                SELECT resolution
                FROM historical_bugs
                WHERE bug_id = ?
                """,
                (historical_id,)
            ).fetchone()

        if historical_row and historical_row["resolution"]:
            resolution = historical_row["resolution"]

        matched_text = item.get("matched_chunk_text", "")

        matched_exception = extract_exception(
            matched_text
        )

        matches.append({
            "matching_bug_id": historical_id,
            "match_type": "historical",
            "summary": item.get("summary", ""),
            "project": item.get("project", ""),
            "component": item.get("component", ""),
            "exception_type": matched_exception,
            "error_message": None,
            "similarity_score": round(score, 4),
            "match_classification": classification,
            "root_cause": None,
            "resolution_summary": resolution,
            "match_explanation": build_explanation(
                score,
                current_exception,
                matched_exception,
                "historical"
            )
        })

    return matches
def get_verified_resolution_matches(
    bug_report: Dict[str, Any],
    bug_id: str,
    verified_resolutions: Optional[List[Dict[str, Any]]] = None
) -> List[Dict[str, Any]]:
    """Convert trusted verified resolutions into duplicate matches."""

    matches = []
    query = prepare_bug_text(bug_report)
    current_exception = extract_exception(query)

    for item in (verified_resolutions or []):

        if not isinstance(item, dict):
            continue

        resolution_bug_id = item.get("bug_id")
        resolution_id = item.get("resolution_id")
        confirmed_fix = item.get("confirmed_fix")

        # Never match the current bug against its own resolution.
        if not resolution_bug_id or resolution_bug_id == bug_id:
            continue

        if not resolution_id or not confirmed_fix:
            continue

        try:
            score = float(item.get("similarity_score", 0.0))
        except (TypeError, ValueError):
            continue

        if not np.isfinite(score):
            continue

        score = max(0.0, min(1.0, score))
        classification = classify_score(score)

        if not classification:
            continue

        root_cause = item.get("root_cause", "")
        validation_notes = item.get("validation_notes", "")

        matches.append({
            "matching_bug_id": resolution_bug_id,
            "match_type": "verified_resolution",
            "resolution_id": resolution_id,
            "summary": f"Verified resolution for bug {resolution_bug_id}",
            "project": "",
            "component": "",
            "exception_type": None,
            "error_message": None,
            "similarity_score": round(score, 4),
            "match_classification": classification,
            "root_cause": root_cause,
            "resolution_summary": confirmed_fix,
            "confirmed_fix": confirmed_fix,
            "validation_notes": validation_notes,
            "match_explanation": build_explanation(
                score,
                current_exception,
                None,
                "verified_resolution"
            )
        })

    return matches

def detect_duplicates(
    bug_report: Dict[str, Any],
    bug_id: str,
    top_k: int = 5,
    verified_resolutions: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Detect likely duplicates and related bugs using semantic similarity.

    Searches historical bugs, submitted bug reports, and approved
    developer-confirmed resolutions.
    """

    historical_matches = get_historical_matches(
        bug_report,
        top_k
    )

    submitted_matches = get_submitted_bug_matches(
        bug_report,
        bug_id,
        top_k
    )

    verified_matches = get_verified_resolution_matches(
        bug_report,
        bug_id,
        verified_resolutions
    )

    all_matches = (
        historical_matches
        + submitted_matches
        + verified_matches
    )

    all_matches.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    all_matches = all_matches[:top_k]

    if not all_matches:
        return {
            "duplicate_status": "new_unmatched",
            "is_duplicate": False,
            "matching_bug_ids": [],
            "matches": [],
            "analysis_summary": (
                "No sufficiently similar historical, submitted, "
                "or verified-resolution records were identified."
            ),
            "agent_version": AGENT_VERSION
        }

    has_duplicate = any(
        match["match_classification"] == "likely_duplicate"
        for match in all_matches
    )

    if has_duplicate:
        status = "likely_duplicate"
        summary = (
            "One or more existing records have similarity scores "
            "above the likely-duplicate threshold."
        )
    else:
        status = "related_issue"
        summary = (
            "Related records were found, but none crossed "
            "the likely-duplicate threshold."
        )

    return {
        "duplicate_status": status,
        "is_duplicate": has_duplicate,
        "matching_bug_ids": [
            match["matching_bug_id"]
            for match in all_matches
        ],
        "matches": all_matches,
        "analysis_summary": summary,
        "agent_version": AGENT_VERSION
    }