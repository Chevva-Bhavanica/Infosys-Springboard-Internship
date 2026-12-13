
import hashlib
import json
import uuid
from verified_retrieval import rebuild_verified_index
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query

from app_database import get_connection
from schemas import (
    ResolutionCreate,
    ResolutionOut,
    ResolutionApproval,
    ResolutionRejection,
)

router = APIRouter(
    prefix="/resolutions",
    tags=["Verified Resolutions"]
)


def serialize_resolution(row):
    data = dict(row)
    data["developer_confirmed"] = bool(
        data["developer_confirmed"]
    )
    return data


def validate_text(value, field, max_length=10000):
    value = value.strip()

    if not value:
        raise HTTPException(
            status_code=422,
            detail=f"{field} is required."
        )

    if len(value) > max_length:
        raise HTTPException(
            status_code=422,
            detail=f"{field} exceeds {max_length} characters."
        )

    return value


@router.post(
    "",
    response_model=ResolutionOut,
    status_code=201
)
def create_resolution(payload: ResolutionCreate):

    bug_id = payload.bug_id.strip().upper()

    root_cause = validate_text(
        payload.root_cause, "Root cause"
    )
    resolution = validate_text(
        payload.resolution, "Resolution"
    )
    confirmed_fix = validate_text(
        payload.confirmed_fix, "Confirmed fix"
    )
    validation_notes = validate_text(
        payload.validation_notes, "Validation notes"
    )
    developer_name = validate_text(
        payload.developer_name, "Developer name", 200
    )

    if not payload.developer_confirmed:
        raise HTTPException(
            status_code=422,
            detail=(
                "Only explicitly developer-confirmed fixes "
                "can be submitted."
            )
        )

    canonical_content = json.dumps(
        {
            "bug_id": bug_id,
            "root_cause": root_cause,
            "resolution": resolution,
            "confirmed_fix": confirmed_fix,
        },
        sort_keys=True,
        ensure_ascii=False
    )

    content_hash = hashlib.sha256(
        canonical_content.encode("utf-8")
    ).hexdigest()

    resolution_id = (
        "RES-" + uuid.uuid4().hex[:12].upper()
    )

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    with get_connection() as conn:

        bug = conn.execute(
            """
            SELECT bug_id
            FROM bug_reports
            WHERE bug_id = ?
            """,
            (bug_id,)
        ).fetchone()

        if not bug:
            raise HTTPException(
                status_code=404,
                detail="Bug report not found."
            )

        existing = conn.execute(
            """
            SELECT resolution_id
            FROM verified_resolutions
            WHERE bug_id = ?
            """,
            (bug_id,)
        ).fetchone()

        if existing:
            raise HTTPException(
                status_code=409,
                detail=(
                    "A resolution has already been submitted "
                    f"for this bug: {existing['resolution_id']}."
                )
            )

        conn.execute(
            """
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
                index_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 'pending', ?, ?, 'pending')
            """,
            (
                resolution_id,
                bug_id,
                root_cause,
                resolution,
                confirmed_fix,
                validation_notes,
                developer_name,
                content_hash,
                created_at
            )
        )

        row = conn.execute(
            """
            SELECT *
            FROM verified_resolutions
            WHERE resolution_id = ?
            """,
            (resolution_id,)
        ).fetchone()

        return serialize_resolution(row)


@router.get(
    "",
    response_model=list[ResolutionOut]
)
def list_resolutions(
    approval_status: str = Query(
        default=None,
        pattern="^(pending|approved|rejected)$"
    ),
    limit: int = Query(default=50, ge=1, le=100)
):

    with get_connection() as conn:

        if approval_status:
            rows = conn.execute(
                """
                SELECT *
                FROM verified_resolutions
                WHERE approval_status = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (approval_status, limit)
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT *
                FROM verified_resolutions
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,)
            ).fetchall()

        return [
            serialize_resolution(row)
            for row in rows
        ]


@router.get(
    "/{resolution_id}",
    response_model=ResolutionOut
)
def get_resolution(resolution_id: str):

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM verified_resolutions
            WHERE resolution_id = ?
            """,
            (resolution_id,)
        ).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="Resolution not found."
            )

        return serialize_resolution(row)


@router.post(
    "/{resolution_id}/approve",
    response_model=ResolutionOut
)
def approve_resolution(
    resolution_id: str,
    payload: ResolutionApproval
):
    approved_by = validate_text(
        payload.approved_by,
        "Approver name",
        200
    )

    approved_at = datetime.now(
        timezone.utc
    ).isoformat()

    # Step 1: Validate and commit approval.
    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM verified_resolutions
            WHERE resolution_id = ?
            """,
            (resolution_id,)
        ).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="Resolution not found."
            )

        if row["approval_status"] != "pending":
            raise HTTPException(
                status_code=409,
                detail="Only pending resolutions can be approved."
            )

        if not row["developer_confirmed"]:
            raise HTTPException(
                status_code=422,
                detail="Developer confirmation is required."
            )

        conn.execute(
            """
            UPDATE verified_resolutions
            SET approval_status = 'approved',
                approved_at = ?,
                approved_by = ?,
                index_status = 'pending'
            WHERE resolution_id = ?
            """,
            (approved_at, approved_by, resolution_id)
        )

    # Step 2: Rebuild the verified-fix index.
    try:
        rebuild_result = rebuild_verified_index()

        if rebuild_result["status"] != "success":
            raise RuntimeError(
                rebuild_result.get(
                    "message",
                    "Verified index was not built."
                )
            )

    except Exception as exc:

        # Approval remains recorded, but retrieval is disabled.
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE verified_resolutions
                SET index_status = 'failed'
                WHERE resolution_id = ?
                  AND approval_status = 'approved'
                """,
                (resolution_id,)
            )

        raise HTTPException(
            status_code=500,
            detail=(
                "Resolution was approved, but verified indexing "
                f"failed: {str(exc)}"
            )
        )

    # Step 3: Return the latest database record.
    with get_connection() as conn:
        updated = conn.execute(
            """
            SELECT *
            FROM verified_resolutions
            WHERE resolution_id = ?
            """,
            (resolution_id,)
        ).fetchone()

    return serialize_resolution(updated)


@router.post(
    "/{resolution_id}/reject",
    response_model=ResolutionOut
)
def reject_resolution(
    resolution_id: str,
    payload: ResolutionRejection
):

    rejected_by = validate_text(
        payload.rejected_by, "Reviewer name", 200
    )
    rejection_reason = validate_text(
        payload.rejection_reason, "Rejection reason"
    )

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM verified_resolutions
            WHERE resolution_id = ?
            """,
            (resolution_id,)
        ).fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="Resolution not found."
            )

        if row["approval_status"] != "pending":
            raise HTTPException(
                status_code=409,
                detail="Only pending resolutions can be rejected."
            )
        rejected_at = datetime.now(
            timezone.utc
        ).isoformat()

        conn.execute(
            """
            UPDATE verified_resolutions
            SET approval_status = 'rejected',
                rejected_by = ?,
                rejection_reason = ?,
                rejected_at = ?,
                index_status = 'pending'
            WHERE resolution_id = ?
            """,
            (
                rejected_by,
                rejection_reason,
                rejected_at,
                resolution_id
            )
        )
        updated = conn.execute(
            """
            SELECT *
            FROM verified_resolutions
            WHERE resolution_id = ?
            """,
            (resolution_id,)
        ).fetchone()

        return serialize_resolution(updated)
