
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from app_database import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent
HISTORICAL_DB_PATH = (
    BASE_DIR / "data" / "processed" / "historical_bugs.db"
)


def safe_json(value):
    """Parse JSON safely without interrupting analytics."""
    if not value:
        return {}

    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return {}


def load_submitted_bugs():
    """Load submitted bugs together with their agent analysis."""

    records = []

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                b.*,
                a.context_json,
                a.status AS agent_status,
                t.result_json AS triage_json
            FROM bug_reports b
            LEFT JOIN agent_contexts a
                ON b.bug_id = a.bug_id
            LEFT JOIN triage_results t
                ON b.bug_id = t.bug_id
            ORDER BY b.created_at DESC
        """).fetchall()

        for row in rows:
            bug = dict(row)

            context = safe_json(bug.get("context_json"))
            triage = (
                context.get("triage")
                or safe_json(bug.get("triage_json"))
            )

            log_analysis = context.get("log_analysis") or {}
            root_cause = context.get("root_cause") or {}
            duplicate = context.get("duplicate_detection") or {}
            remediation = context.get("remediation") or {}

            hypotheses = root_cause.get("hypotheses") or []
            recommendations = remediation.get("recommendations") or []

            records.append({
                "bug_id": bug["bug_id"],
                "source": "submitted",
                "title": bug.get("title") or "",
                "project": bug.get("project_name") or "",
                "component": (
                    triage.get("affected_component") or "Unknown"
                ),
                "severity": bug.get("severity") or "Unknown",
                "priority": triage.get("priority") or "Unknown",
                "exception_type": (
                    log_analysis.get("exception_type") or "Unknown"
                ),
                "error_message": (
                    log_analysis.get("error_message") or ""
                ),
                "status": bug.get("status") or "Unknown",
                "created_at": bug.get("created_at") or "",
                "root_cause_hypotheses": hypotheses,
                "remediation_recommendations": recommendations,
                "duplicate_status": (
                    duplicate.get("duplicate_status") or "unknown"
                ),
                "agent_status": bug.get("agent_status") or "pending",
                "search_text": " ".join([
                    bug.get("title") or "",
                    bug.get("description") or "",
                    bug.get("stack_trace") or "",
                    bug.get("error_logs") or "",
                    log_analysis.get("error_message") or ""
                ])
            })

    return records


def load_historical_bugs():
    """Load historical Eclipse bug records."""

    if not HISTORICAL_DB_PATH.exists():
        raise FileNotFoundError(
            "Historical bug database was not found."
        )

    conn = sqlite3.connect(HISTORICAL_DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        rows = conn.execute("""
            SELECT
                bug_id,
                source,
                issue_url,
                project,
                component,
                status,
                resolution,
                severity,
                priority,
                summary,
                description,
                comments,
                created_at,
                updated_at,
                is_open
            FROM historical_bugs
        """).fetchall()

        records = []

        for row in rows:
            bug = dict(row)

            records.append({
                "bug_id": str(bug.get("bug_id") or ""),
                "source": "historical",
                "title": bug.get("summary") or "",
                "project": bug.get("project") or "",
                "component": bug.get("component") or "Unknown",
                "severity": bug.get("severity") or "Unknown",
                "priority": bug.get("priority") or "Unknown",
                "exception_type": "Unknown",
                "error_message": "",
                "status": bug.get("status") or "Unknown",
                "resolution": bug.get("resolution") or "",
                "created_at": bug.get("created_at") or "",
                "root_cause_hypotheses": [],
                "remediation_recommendations": [],
                "duplicate_status": "unknown",
                "agent_status": "not_applicable",
                "search_text": " ".join([
                    bug.get("summary") or "",
                    bug.get("description") or "",
                    bug.get("comments") or ""
                ])
            })

        return records

    finally:
        conn.close()


def load_all_bugs():
    """Combine both sources while preserving source identity."""

    return load_submitted_bugs() + load_historical_bugs()


def filter_bugs(
    records,
    component=None,
    severity=None,
    priority=None,
    exception_type=None,
    start_date=None,
    end_date=None,
    source=None
):
    """Apply common analytics filters."""

    def matches(value, expected):
        if not expected:
            return True

        return str(value or "").strip().casefold() == (
            str(expected).strip().casefold()
        )

    filtered = []

    for bug in records:

        if not matches(bug.get("source"), source):
            continue

        if not matches(bug.get("component"), component):
            continue

        if not matches(bug.get("severity"), severity):
            continue

        if not matches(bug.get("priority"), priority):
            continue

        if not matches(bug.get("exception_type"), exception_type):
            continue

        created_at = str(bug.get("created_at") or "")

        # ISO date prefixes allow safe date-range comparison.
        bug_date = created_at[:10]

        if start_date and (
            not bug_date or bug_date < start_date
        ):
            continue

        if end_date and (
            not bug_date or bug_date > end_date
        ):
            continue

        filtered.append(bug)

    return filtered


def generated_timestamp():
    """Return an offset-aware UTC timestamp."""

    return datetime.now(timezone.utc).isoformat()

# ============================================================
# ANALYTICS CALCULATION FUNCTIONS
# ============================================================

from collections import Counter, defaultdict


def distribution(records, field):
    """Calculate frequency and percentage for a field."""

    counts = Counter(
        str(record.get(field) or "Unknown")
        for record in records
    )

    total = len(records)

    items = [
        {
            "name": name,
            "count": count,
            "percentage": round(count * 100 / total, 2)
            if total else 0.0
        }
        for name, count in counts.most_common()
    ]

    return {
        "total": total,
        "items": items
    }


def get_overview(records):
    """Calculate overall bug analytics."""

    source_counts = Counter(
        record.get("source", "Unknown")
        for record in records
    )

    duplicate_count = sum(
        1 for record in records
        if record.get("duplicate_status") in {
            "likely_duplicate",
            "related_issue"
        }
    )

    analyzed_count = sum(
        1 for record in records
        if record.get("agent_status") in {
            "completed",
            "partial"
        }
    )

    return {
        "total_bugs": len(records),
        "submitted_bugs": source_counts.get("submitted", 0),
        "historical_bugs": source_counts.get("historical", 0),
        "duplicate_bugs": duplicate_count,
        "analyzed_bugs": analyzed_count,
        "source_breakdown": dict(source_counts)
    }


def get_error_patterns(records):
    """Identify recurring exception types."""

    groups = defaultdict(list)

    for record in records:

        if record.get("source") != "submitted":
            continue

        exception = record.get("exception_type") or "Unknown"

        if exception == "Unknown":
            continue

        groups[exception].append(
            record.get("title") or record.get("bug_id", "")
        )

    items = []

    for exception, examples in sorted(
        groups.items(),
        key=lambda item: len(item[1]),
        reverse=True
    ):
        items.append({
            "exception_type": exception,
            "count": len(examples),
            "examples": examples[:5]
        })

    return {
        "total": sum(item["count"] for item in items),
        "items": items
    }


def get_root_cause_patterns(records):
    """Aggregate root-cause categories from submitted bugs."""

    groups = defaultdict(list)

    for record in records:

        if record.get("source") != "submitted":
            continue

        seen_categories = set()

        for hypothesis in record.get(
            "root_cause_hypotheses", []
        ):

            category = str(
                hypothesis.get("category") or "Uncategorized"
            ).strip()

            if category in seen_categories:
                continue

            seen_categories.add(category)

            groups[category].append({
                "bug_id": record["bug_id"],
                "hypothesis": hypothesis.get("hypothesis", ""),
                "confidence": hypothesis.get("confidence")
            })

    items = []

    for category, entries in sorted(
        groups.items(),
        key=lambda item: len(item[1]),
        reverse=True
    ):

        confidences = [
            entry["confidence"]
            for entry in entries
            if isinstance(entry["confidence"], (int, float))
        ]

        items.append({
            "category": category,
            "count": len(entries),
            "hypotheses": [
                entry["hypothesis"]
                for entry in entries[:5]
            ],
            "average_confidence": round(
                sum(confidences) / len(confidences), 3
            ) if confidences else None
        })

    return {
        "total": sum(item["count"] for item in items),
        "items": items
    }


def get_remediation_patterns(records):
    """Summarize recommendation approaches from submitted bugs."""

    groups = defaultdict(set)

    for record in records:

        if record.get("source") != "submitted":
            continue

        for recommendation in record.get(
            "remediation_recommendations", []
        ):

            title = str(
                recommendation.get("title") or ""
            ).strip()

            component = str(
                recommendation.get("affected_component")
                or record.get("component")
                or "Unknown"
            )

            if title:
                groups[component].add(title)

    return {
        "total_recommendations": sum(
            len(titles) for titles in groups.values()
        ),
        "items": [
            {
                "component": component,
                "recommendation_count": len(titles),
                "recommendations": sorted(titles)[:5]
            }
            for component, titles in sorted(
                groups.items(),
                key=lambda item: len(item[1]),
                reverse=True
            )
        ]
    }


def get_trends(records, interval="month"):
    """Calculate bug frequency over time."""

    if interval not in {"day", "month"}:
        raise ValueError("Interval must be day or month.")

    counts = Counter()

    for record in records:

        created_at = str(record.get("created_at") or "")

        if len(created_at) < 10:
            continue

        period = (
            created_at[:10]
            if interval == "day"
            else created_at[:7]
        )

        counts[period] += 1

    items = [
        {
            "period": period,
            "count": count
        }
        for period, count in sorted(counts.items())
    ]

    return {
        "interval": interval,
        "total": sum(counts.values()),
        "items": items
    }
