
import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from agents.triage_agent import triage_bug
from agents.log_analysis_agent import analyze_logs
from agents.root_cause_agent import analyze_root_cause
from agents.duplicate_detection_agent import detect_duplicates
from agents.remediation_agent import generate_remediation

from app_database import get_connection
from schemas import BugReportOut, BugSubmissionResponse

from retrieval import find_similar_bugs
from verified_retrieval import find_similar_verified_resolutions


router = APIRouter(tags=["Bug Reports"])

UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".txt", ".log", ".json", ".csv", ".pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_FILES = 5
SEVERITIES = {"Low", "Medium", "High", "Critical"}


# ============================================================
# FILE VALIDATION
# ============================================================

def validate_file_content(filename: str, content: bytes):

    ext = Path(filename).suffix.lower()

    if ext == ".pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(
            400,
            detail=f"{filename}: file does not appear to be a valid PDF."
        )

    if ext == ".json":
        try:
            json.loads(content.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise HTTPException(
                400,
                detail=f"{filename}: invalid JSON file."
            )

    if ext in {".txt", ".log", ".csv"}:
        try:
            content.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(
                400,
                detail=f"{filename}: file must be UTF-8 text."
            )


# ============================================================
# SERIALIZE BUG DATA
# ============================================================

def serialize_bug(conn, row):

    attachments = conn.execute(
        """
        SELECT original_name, file_type, file_size, sha256
        FROM attachments
        WHERE bug_id=?
        """,
        (row["bug_id"],)
    ).fetchall()

    triage_row = conn.execute(
        """
        SELECT result_json, status, error
        FROM triage_results
        WHERE bug_id=?
        """,
        (row["bug_id"],)
    ).fetchone()

    context_row = conn.execute(
        """
        SELECT context_json, status, error
        FROM agent_contexts
        WHERE bug_id=?
        """,
        (row["bug_id"],)
    ).fetchone()

    triage_data = None
    triage_status = "pending"
    triage_error = None

    agent_context = None

    log_analysis_data = None
    log_analysis_status = "pending"
    log_analysis_error = None

    root_cause_data = None
    root_cause_status = "pending"
    root_cause_error = None

    duplicate_detection_data = None
    duplicate_detection_status = "pending"
    duplicate_detection_error = None

    remediation_data = None
    remediation_status = "pending"
    remediation_error = None

    orchestration_status = "pending"

    retrieval_status = "pending"
    verified_retrieval_status = "pending"

    similar_bugs = []
    verified_resolutions = []

    # --------------------------------------------------------
    # TRIAGE
    # --------------------------------------------------------

    if triage_row:

        triage_status = triage_row["status"]
        triage_error = triage_row["error"]

        if triage_row["result_json"]:
            triage_data = json.loads(
                triage_row["result_json"]
            )

    # --------------------------------------------------------
    # AGENT CONTEXT
    # --------------------------------------------------------

    if context_row:

        agent_context = json.loads(
            context_row["context_json"]
        )

        log_analysis_data = agent_context.get(
            "log_analysis"
        )

        log_analysis_status = agent_context.get(
            "log_analysis_status", "pending"
        )

        log_analysis_error = agent_context.get(
            "log_analysis_error"
        )

        root_cause_data = agent_context.get(
            "root_cause"
        )

        root_cause_status = agent_context.get(
            "root_cause_status", "pending"
        )

        root_cause_error = agent_context.get(
            "root_cause_error"
        )

        duplicate_detection_data = agent_context.get(
            "duplicate_detection"
        )

        duplicate_detection_status = agent_context.get(
            "duplicate_detection_status", "pending"
        )

        duplicate_detection_error = agent_context.get(
            "duplicate_detection_error"
        )

        remediation_data = agent_context.get(
            "remediation"
        )

        remediation_status = agent_context.get(
            "remediation_status", "pending"
        )

        remediation_error = agent_context.get(
            "remediation_error"
        )

        orchestration_status = context_row["status"]

        retrieval_status = agent_context.get(
            "retrieval_status", "pending"
        )

        verified_retrieval_status = agent_context.get(
            "verified_retrieval_status", "pending"
        )

        similar_bugs = agent_context.get(
            "similar_bugs", []
        )

        verified_resolutions = agent_context.get(
            "retrieved_verified_resolutions", []
        )

    return {
        **dict(row),

        "attachments": [
            dict(a) for a in attachments
        ],

        "triage": triage_data,
        "triage_status": triage_status,
        "triage_error": triage_error,

        "log_analysis": log_analysis_data,
        "log_analysis_status": log_analysis_status,
        "log_analysis_error": log_analysis_error,

        "root_cause": root_cause_data,
        "root_cause_status": root_cause_status,
        "root_cause_error": root_cause_error,

        "duplicate_detection": duplicate_detection_data,
        "duplicate_detection_status": duplicate_detection_status,
        "duplicate_detection_error": duplicate_detection_error,

        "remediation": remediation_data,
        "remediation_status": remediation_status,
        "remediation_error": remediation_error,

        "similar_bugs": similar_bugs,
        "retrieval_status": retrieval_status,

        "retrieved_verified_resolutions": verified_resolutions,
        "verified_retrieval_status": verified_retrieval_status,

        "agent_context": agent_context,
        "orchestration_status": orchestration_status
    }


# ============================================================
# CREATE BUG REPORT
# ============================================================

@router.post(
    "/bugs",
    response_model=BugSubmissionResponse,
    status_code=201
)
async def create_bug(

    title: str = Form(...),
    project_name: str = Form(""),
    programming_language: str = Form(""),
    severity: str = Form(...),
    description: str = Form(...),
    stack_trace: str = Form(""),
    error_logs: str = Form(""),
    files: List[UploadFile] = File(default=[]),

):

    # --------------------------------------------------------
    # 1. VALIDATE TEXT FIELDS
    # --------------------------------------------------------

    title = title.strip()
    description = description.strip()
    project_name = project_name.strip()
    programming_language = programming_language.strip()

    if not title:
        raise HTTPException(
            422,
            detail="Bug title is required."
        )

    if len(title) > 180:
        raise HTTPException(
            422,
            detail="Bug title must be 180 characters or fewer."
        )

    if not description:
        raise HTTPException(
            422,
            detail="Bug description is required."
        )

    if len(description) > 20000:
        raise HTTPException(
            422,
            detail="Bug description must be 20,000 characters or fewer."
        )

    severity = severity.strip()

    if severity not in SEVERITIES:
        raise HTTPException(
            422,
            detail="Severity must be Low, Medium, High, or Critical."
        )

    if len(stack_trace) > 100000 or len(error_logs) > 100000:
        raise HTTPException(
            422,
            detail=(
                "Stack trace and error logs must each be "
                "100,000 characters or fewer."
            )
        )

    # --------------------------------------------------------
    # 2. VALIDATE UPLOADED FILES
    # --------------------------------------------------------

    files = files or []

    if len(files) > MAX_FILES:
        raise HTTPException(
            400,
            detail=f"You can upload at most {MAX_FILES} files."
        )

    prepared = []
    total_bytes = 0

    for upload in files:

        if not upload.filename:
            continue

        original_name = Path(
            upload.filename.replace("\\", "/")
        ).name

        ext = Path(original_name).suffix.lower()

        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                400,
                detail=(
                    f"Unsupported file type: {ext or 'no extension'}. "
                    "Allowed: TXT, LOG, JSON, CSV, PDF."
                )
            )

        content = await upload.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                413,
                detail=(
                    f"{original_name} exceeds the 10 MB per-file limit."
                )
            )

        total_bytes += len(content)

        if total_bytes > 25 * 1024 * 1024:
            raise HTTPException(
                413,
                detail="Combined upload size cannot exceed 25 MB."
            )

        validate_file_content(original_name, content)

        digest = hashlib.sha256(content).hexdigest()

        stored_name = f"{uuid.uuid4().hex}{ext}"

        prepared.append((
            original_name,
            stored_name,
            ext[1:],
            len(content),
            digest,
            content
        ))

    # --------------------------------------------------------
    # 3. GENERATE BUG ID AND TIMESTAMP
    # --------------------------------------------------------

    bug_id = f"BUG-{uuid.uuid4().hex[:8].upper()}"

    created_at = datetime.now(timezone.utc).isoformat()

    saved_paths = []

    try:

        # ----------------------------------------------------
        # 4. SAVE UPLOADED FILES
        # ----------------------------------------------------

        for item in prepared:

            path = UPLOAD_DIR / item[1]

            path.write_bytes(item[5])

            saved_paths.append(path)

        # ----------------------------------------------------
        # 5. STORE BUG REPORT AND ATTACHMENT DETAILS
        # ----------------------------------------------------

        with get_connection() as conn:

            conn.execute(
                """
                INSERT INTO bug_reports
                (
                    bug_id,
                    title,
                    project_name,
                    programming_language,
                    severity,
                    description,
                    stack_trace,
                    error_logs,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    bug_id,
                    title,
                    project_name,
                    programming_language,
                    severity,
                    description,
                    stack_trace,
                    error_logs,
                    "Submitted",
                    created_at
                )
            )

            for item in prepared:

                conn.execute(
                    """
                    INSERT INTO attachments
                    (
                        bug_id,
                        original_name,
                        stored_name,
                        file_type,
                        file_size,
                        sha256
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        bug_id,
                        item[0],
                        item[1],
                        item[2],
                        item[3],
                        item[4]
                    )
                )

            row = conn.execute(
                """
                SELECT *
                FROM bug_reports
                WHERE bug_id = ?
                """,
                (bug_id,)
            ).fetchone()

            bug_data = serialize_bug(conn, row)

        # ----------------------------------------------------
        # 6. PREPARE RETRIEVAL QUERY
        # ----------------------------------------------------

        query = "\n".join([
            title,
            project_name,
            programming_language,
            description,
            stack_trace,
            error_logs
        ])

        retrieval_context = {
            "project_name": project_name,
            "programming_language": programming_language,
            "title": title,
            "description": description
        }

        # ----------------------------------------------------
        # 7. RETRIEVE SIMILAR HISTORICAL BUGS
        # ----------------------------------------------------

        try:

            similar_bugs = find_similar_bugs(
                query,
                top_k=5,
                context=retrieval_context
            )

            similar_bugs = similar_bugs or []

            retrieval_status = "completed"

        except Exception as retrieval_error:

            print(
                "Historical bug retrieval error:",
                retrieval_error
            )

            similar_bugs = []

            retrieval_status = "unavailable"

        bug_data["similar_bugs"] = similar_bugs
        bug_data["retrieval_status"] = retrieval_status

        # ----------------------------------------------------
        # 8. RETRIEVE APPROVED VERIFIED RESOLUTIONS (M4.2)
        # ----------------------------------------------------

        try:

            verified_resolutions = (
                find_similar_verified_resolutions(
                    query,
                    top_k=5,
                    exclude_bug_id=bug_id
                )
            )

            verified_resolutions = verified_resolutions or []

            verified_retrieval_status = "completed"

        except Exception as verified_retrieval_error:

            print(
                "Verified resolution retrieval error:",
                verified_retrieval_error
            )

            verified_resolutions = []

            verified_retrieval_status = "unavailable"

        bug_data["retrieved_verified_resolutions"] = (
            verified_resolutions
        )

        bug_data["verified_retrieval_status"] = (
            verified_retrieval_status
        )

        # ----------------------------------------------------
        # 9. INITIALIZE AGENT OUTPUTS
        # ----------------------------------------------------

        triage_data = None
        log_analysis_data = None
        root_cause_data = None
        duplicate_detection_data = None
        remediation_data = None

        triage_status = "pending"
        log_analysis_status = "pending"
        root_cause_status = "pending"
        duplicate_detection_status = "pending"
        remediation_status = "pending"

        triage_error = None
        log_analysis_error = None
        root_cause_error = None
        duplicate_detection_error = None
        remediation_error = None

        # ----------------------------------------------------
        # A. TRIAGE AGENT (M2.1)
        # ----------------------------------------------------

        try:

            triage_result = triage_bug({
                "title": title,
                "description": description,
                "project_name": project_name,
                "programming_language": programming_language,
                "severity": severity
            })

            triage_data = (
                triage_result.model_dump()
                if hasattr(triage_result, "model_dump")
                else triage_result.dict()
            )

            triage_status = "completed"

            with get_connection() as conn:

                conn.execute(
                    """
                    INSERT OR REPLACE INTO triage_results
                    (
                        bug_id,
                        result_json,
                        status,
                        error,
                        analyzed_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        bug_id,
                        json.dumps(triage_data),
                        "completed",
                        None,
                        datetime.now(timezone.utc).isoformat()
                    )
                )

        except Exception as exc:

            triage_status = "failed"
            triage_error = str(exc)[:1000]

            print("Triage Agent error:", exc)

        # ----------------------------------------------------
        # B. LOG ANALYSIS AGENT (M2.2)
        # ----------------------------------------------------

        try:

            log_result = analyze_logs({
                "title": title,
                "description": description,
                "stack_trace": stack_trace,
                "error_logs": error_logs
            })

            log_analysis_data = (
                log_result.model_dump()
                if hasattr(log_result, "model_dump")
                else log_result.dict()
            )

            log_analysis_status = "completed"

        except Exception as exc:

            log_analysis_status = "failed"
            log_analysis_error = str(exc)[:1000]

            print("Log Analysis Agent error:", exc)

        # ----------------------------------------------------
        # C. ROOT CAUSE AGENT (M3.1 + M4.2)
        # ----------------------------------------------------

        try:

            root_cause_data = await analyze_root_cause(
                bug_report=bug_data,
                triage=triage_data or {},
                log_analysis=log_analysis_data or {},
                similar_bugs=similar_bugs or [],
                verified_resolutions=verified_resolutions or []
            )

            root_cause_status = "completed"

        except Exception as exc:

            root_cause_status = "failed"
            root_cause_error = str(exc)[:1000]

            print("Root Cause Agent error:", exc)

        # ----------------------------------------------------
        # D. DUPLICATE DETECTION AGENT (M3.2 + M4.2)
        # ----------------------------------------------------

        try:

            duplicate_detection_data = detect_duplicates(
                bug_report=bug_data,
                bug_id=bug_id,
                top_k=5,
                verified_resolutions=verified_resolutions or []
            )

            duplicate_detection_status = "completed"

        except Exception as exc:

            duplicate_detection_status = "failed"
            duplicate_detection_error = str(exc)[:1000]

            print("Duplicate Detection Agent error:", exc)

        # ----------------------------------------------------
        # E. REMEDIATION AGENT (M3.3 + M4.2)
        # ----------------------------------------------------

        try:

            remediation_data = await generate_remediation(
                bug_report=bug_data,
                triage=triage_data or {},
                log_analysis=log_analysis_data or {},
                root_cause=root_cause_data or {},
                duplicate_detection=duplicate_detection_data or {},
                similar_bugs=similar_bugs or [],
                verified_resolutions=verified_resolutions or []
            )

            remediation_status = "completed"

        except Exception as exc:

            remediation_status = "failed"
            remediation_error = str(exc)[:1000]

            print("Remediation Agent error:", exc)

        # ----------------------------------------------------
        # 10. COMBINE AGENT OUTPUTS
        # ----------------------------------------------------

        agent_context = {

            "bug_id": bug_id,

            "retrieval_status": retrieval_status,
            "similar_bugs": similar_bugs or [],

            "verified_retrieval_status": verified_retrieval_status,
            "retrieved_verified_resolutions": (
                verified_resolutions or []
            ),

            "triage": triage_data,
            "triage_status": triage_status,
            "triage_error": triage_error,

            "log_analysis": log_analysis_data,
            "log_analysis_status": log_analysis_status,
            "log_analysis_error": log_analysis_error,

            "root_cause": root_cause_data,
            "root_cause_status": root_cause_status,
            "root_cause_error": root_cause_error,

            "duplicate_detection": duplicate_detection_data,
            "duplicate_detection_status": duplicate_detection_status,
            "duplicate_detection_error": duplicate_detection_error,

            "remediation": remediation_data,
            "remediation_status": remediation_status,
            "remediation_error": remediation_error
        }

        # ----------------------------------------------------
        # 11. DETERMINE ORCHESTRATION STATUS
        # ----------------------------------------------------

        statuses = [
            triage_status,
            log_analysis_status,
            root_cause_status,
            duplicate_detection_status,
            remediation_status
        ]

        if all(status == "completed" for status in statuses):

            orchestration_status = "completed"

        elif all(status == "failed" for status in statuses):

            orchestration_status = "failed"

        else:

            orchestration_status = "partial"

        # ----------------------------------------------------
        # 12. PERSIST COMMON AGENT CONTEXT
        # ----------------------------------------------------

        context_error = (
            triage_error
            or log_analysis_error
            or root_cause_error
            or duplicate_detection_error
            or remediation_error
        )

        try:

            with get_connection() as conn:

                conn.execute(
                    """
                    INSERT OR REPLACE INTO agent_contexts
                    (
                        bug_id,
                        context_json,
                        status,
                        error,
                        analyzed_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        bug_id,
                        json.dumps(agent_context),
                        orchestration_status,
                        context_error,
                        datetime.now(timezone.utc).isoformat()
                    )
                )

        except Exception as exc:

            print("Agent context persistence error:", exc)

            orchestration_status = "partial"

        # ----------------------------------------------------
        # 13. ADD RESULTS TO API RESPONSE
        # ----------------------------------------------------

        bug_data["triage"] = triage_data
        bug_data["triage_status"] = triage_status
        bug_data["triage_error"] = triage_error

        bug_data["log_analysis"] = log_analysis_data
        bug_data["log_analysis_status"] = log_analysis_status
        bug_data["log_analysis_error"] = log_analysis_error

        bug_data["root_cause"] = root_cause_data
        bug_data["root_cause_status"] = root_cause_status
        bug_data["root_cause_error"] = root_cause_error

        bug_data["duplicate_detection"] = duplicate_detection_data
        bug_data["duplicate_detection_status"] = duplicate_detection_status
        bug_data["duplicate_detection_error"] = duplicate_detection_error

        bug_data["remediation"] = remediation_data
        bug_data["remediation_status"] = remediation_status
        bug_data["remediation_error"] = remediation_error

        bug_data["agent_context"] = agent_context
        bug_data["orchestration_status"] = orchestration_status

        return bug_data

    except Exception:

        # Remove saved files if submission fails.
        for path in saved_paths:
            path.unlink(missing_ok=True)

        raise


# ============================================================
# GET ALL BUG REPORTS
# ============================================================

@router.get(
    "/bugs",
    response_model=List[BugReportOut]
)
def list_bugs(limit: int = 50):

    limit = max(1, min(limit, 100))

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT *
            FROM bug_reports
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [
            serialize_bug(conn, row)
            for row in rows
        ]


# ============================================================
# GET SINGLE BUG REPORT
# ============================================================

@router.get(
    "/bugs/{bug_id}",
    response_model=BugReportOut
)
def get_bug(bug_id: str):

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM bug_reports
            WHERE bug_id=?
            """,
            (bug_id,)
        ).fetchone()

        if not row:

            raise HTTPException(
                404,
                detail="Bug report not found."
            )

        return serialize_bug(conn, row)
