
import pytest
from fastapi.testclient import TestClient

import app_database
import routes.bugs as bug_routes

from main import app
from agents.triage_agent import TriageOutput
from agents.log_analysis_agent import LogAnalysisOutput


# ---------------------------------------------------------
# MOCK AGENT OUTPUTS
# ---------------------------------------------------------

def make_triage():
    return TriageOutput(
        bug_category="Functional",
        severity="High",
        priority="P1",
        affected_component="Authentication",
        confidence=0.90,
        reasoning="Authentication failure identified.",
        evidence=["Login failure reported"],
        missing_information=[],
        reported_severity="High"
    )


def make_log_analysis():
    return LogAnalysisOutput(
        exception_type="NullPointerException",
        error_message="User object is null",
        failure_file="LoginService.java",
        failure_class="LoginService",
        failure_method="authenticate",
        line_number=42,
        probable_code_path=["LoginService.authenticate"],
        confidence=0.95,
        reasoning="Null reference identified in login flow.",
        evidence=["NullPointerException at line 42"],
        missing_information=[]
    )


def make_root_cause():
    return {
        "analysis_summary": "A null user reference causes authentication failure.",
        "hypotheses": [
            {
                "hypothesis": "User object is not initialized.",
                "category": "Functional",
                "confidence": 0.90,
                "reasoning": "The exception indicates a null reference.",
                "supporting_current_evidence": [
                    "NullPointerException"
                ],
                "supporting_historical_evidence": [],
                "assumptions": []
            }
        ],
        "retrieved_evidence": [],
        "missing_information": [],
        "agent_version": "root-cause-test-v1"
    }


def make_duplicate_detection():
    return {
        "duplicate_status": "new_unmatched",
        "is_duplicate": False,
        "matching_bug_ids": [],
        "matches": [],
        "analysis_summary": "No matching bugs in the test retrieval results.",
        "agent_version": "duplicate-detection-test-v1"
    }


def make_remediation():
    return {
        "analysis_summary": "Initialize and validate the user object before access.",
        "recommendations": [],
        "retrieved_evidence": [],
        "retrieved_verified_resolutions": [],
        "missing_information": [],
        "agent_version": "remediation-test-v1"
    }


# ---------------------------------------------------------
# ISOLATED END-TO-END TEST FIXTURE
# ---------------------------------------------------------

@pytest.fixture
def isolated_client(tmp_path, monkeypatch):

    db_path = tmp_path / "test_bug_reports.db"
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()

    # Redirect actual database access to a temporary database.
    monkeypatch.setattr(
        app_database,
        "DB_PATH",
        db_path
    )

    # Redirect uploaded files to a temporary directory.
    monkeypatch.setattr(
        bug_routes,
        "UPLOAD_DIR",
        upload_dir
    )

    calls = []

    # Mock historical retrieval.
    def fake_historical_retrieval(*args, **kwargs):
        calls.append("historical_retrieval")
        return []

    # Mock verified-resolution retrieval.
    def fake_verified_retrieval(*args, **kwargs):
        calls.append("verified_retrieval")
        return []

    def fake_triage(bug):
        calls.append("triage")
        return make_triage()

    def fake_log_analysis(bug):
        calls.append("log_analysis")
        return make_log_analysis()

    async def fake_root_cause(
        bug_report,
        triage,
        log_analysis,
        similar_bugs,
        verified_resolutions=None
    ):
        calls.append("root_cause")
        return make_root_cause()

    def fake_duplicate_detection(
        bug_report,
        bug_id,
        top_k=5,
        verified_resolutions=None
    ):
        calls.append("duplicate_detection")
        return make_duplicate_detection()

    async def fake_remediation(
        bug_report,
        triage,
        log_analysis,
        root_cause,
        duplicate_detection,
        similar_bugs,
        verified_resolutions=None
    ):
        calls.append("remediation")
        return make_remediation()

    # Replace external retrieval and agent calls.
    monkeypatch.setattr(
        bug_routes,
        "find_similar_bugs",
        fake_historical_retrieval
    )

    monkeypatch.setattr(
        bug_routes,
        "find_similar_verified_resolutions",
        fake_verified_retrieval
    )

    monkeypatch.setattr(
        bug_routes,
        "triage_bug",
        fake_triage
    )

    monkeypatch.setattr(
        bug_routes,
        "analyze_logs",
        fake_log_analysis
    )

    monkeypatch.setattr(
        bug_routes,
        "analyze_root_cause",
        fake_root_cause
    )

    monkeypatch.setattr(
        bug_routes,
        "detect_duplicates",
        fake_duplicate_detection
    )

    monkeypatch.setattr(
        bug_routes,
        "generate_remediation",
        fake_remediation
    )

    # Entering the context triggers actual FastAPI startup
    # and initializes the isolated database.
    with TestClient(app) as client:
        yield client, calls, upload_dir


# ---------------------------------------------------------
# COMMON SUBMISSION DATA
# ---------------------------------------------------------

def valid_bug_data():

    return {
        "title": "NullPointerException during user login",
        "project_name": "Authentication Service",
        "programming_language": "Java",
        "severity": "High",
        "description": (
            "Login fails when the user object is null."
        ),
        "stack_trace": (
            "java.lang.NullPointerException\n"
            "at LoginService.authenticate(LoginService.java:42)"
        ),
        "error_logs": (
            "ERROR NullPointerException at LoginService.java:42"
        )
    }


# ---------------------------------------------------------
# TEST 1: COMPLETE FIVE-AGENT PIPELINE
# ---------------------------------------------------------

def test_complete_end_to_end_pipeline(isolated_client):

    client, calls, _ = isolated_client

    response = client.post(
        "/api/bugs",
        data=valid_bug_data()
    )

    assert response.status_code == 201

    result = response.json()

    assert result["bug_id"].startswith("BUG-")
    assert result["status"] == "Submitted"

    # Verify all five agents completed.
    assert result["triage_status"] == "completed"
    assert result["log_analysis_status"] == "completed"
    assert result["root_cause_status"] == "completed"
    assert result["duplicate_detection_status"] == "completed"
    assert result["remediation_status"] == "completed"

    assert result["orchestration_status"] == "completed"

    # Verify structured agent outputs.
    assert result["triage"]["bug_category"] == "Functional"

    assert (
        result["log_analysis"]["exception_type"]
        == "NullPointerException"
    )

    assert len(result["root_cause"]["hypotheses"]) == 1

    assert (
        result["duplicate_detection"]["duplicate_status"]
        == "new_unmatched"
    )

    assert result["remediation"]["analysis_summary"]

    # Verify downstream execution order.
    assert calls == [
        "historical_retrieval",
        "verified_retrieval",
        "triage",
        "log_analysis",
        "root_cause",
        "duplicate_detection",
        "remediation"
    ]


# ---------------------------------------------------------
# TEST 2: PERSISTENCE AND GET SINGLE BUG
# ---------------------------------------------------------

def test_bug_persistence_and_get_endpoint(isolated_client):

    client, _, _ = isolated_client

    submitted = client.post(
        "/api/bugs",
        data=valid_bug_data()
    )

    assert submitted.status_code == 201

    bug_id = submitted.json()["bug_id"]

    retrieved = client.get(
        f"/api/bugs/{bug_id}"
    )

    assert retrieved.status_code == 200

    result = retrieved.json()

    assert result["bug_id"] == bug_id
    assert result["triage_status"] == "completed"
    assert result["log_analysis_status"] == "completed"
    assert result["root_cause_status"] == "completed"
    assert result["duplicate_detection_status"] == "completed"
    assert result["remediation_status"] == "completed"

    assert result["orchestration_status"] == "completed"

    assert result["triage"]["affected_component"] == "Authentication"


# ---------------------------------------------------------
# TEST 3: GET ALL BUG REPORTS
# ---------------------------------------------------------

def test_list_bug_reports(isolated_client):

    client, _, _ = isolated_client

    first = client.post(
        "/api/bugs",
        data=valid_bug_data()
    )

    second_data = valid_bug_data()
    second_data["title"] = "Database connection failure"

    second = client.post(
        "/api/bugs",
        data=second_data
    )

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get("/api/bugs")

    assert response.status_code == 200

    results = response.json()

    assert len(results) == 2

    returned_ids = {
        item["bug_id"] for item in results
    }

    assert first.json()["bug_id"] in returned_ids
    assert second.json()["bug_id"] in returned_ids


# ---------------------------------------------------------
# TEST 4: TEXT FILE UPLOAD
# ---------------------------------------------------------

def test_text_file_upload(isolated_client):

    client, _, upload_dir = isolated_client

    files = [
        (
            "files",
            (
                "error_trace.txt",
                b"NullPointerException at LoginService.java:42",
                "text/plain"
            )
        )
    ]

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=files
    )

    assert response.status_code == 201

    result = response.json()

    assert len(result["attachments"]) == 1

    attachment = result["attachments"][0]

    assert attachment["original_name"] == "error_trace.txt"
    assert attachment["file_type"] == "txt"
    assert attachment["file_size"] > 0
    assert attachment["sha256"]

    # Confirm the uploaded file was stored in the isolated directory.
    stored_files = list(upload_dir.iterdir())

    assert len(stored_files) == 1
    assert stored_files[0].exists()


# ---------------------------------------------------------
# TEST 5: UNSUPPORTED FILE TYPE
# ---------------------------------------------------------

def test_unsupported_file_type(isolated_client):

    client, _, upload_dir = isolated_client

    files = [
        (
            "files",
            (
                "malware.exe",
                b"invalid executable",
                "application/octet-stream"
            )
        )
    ]

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=files
    )

    assert response.status_code == 400

    assert "Unsupported file type" in response.json()["detail"]

    # Invalid upload must not create stored files.
    assert list(upload_dir.iterdir()) == []


# ---------------------------------------------------------
# TEST 6: INVALID SEVERITY
# ---------------------------------------------------------

def test_invalid_severity(isolated_client):

    client, _, _ = isolated_client

    data = valid_bug_data()
    data["severity"] = "Urgent"

    response = client.post(
        "/api/bugs",
        data=data
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# TEST 7: EMPTY DESCRIPTION
# ---------------------------------------------------------

def test_empty_description(isolated_client):

    client, _, _ = isolated_client

    data = valid_bug_data()
    data["description"] = "   "

    response = client.post(
        "/api/bugs",
        data=data
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# TEST 8: PARTIAL PIPELINE FAILURE
# ---------------------------------------------------------

def test_partial_pipeline_failure(isolated_client, monkeypatch):

    client, calls, _ = isolated_client

    async def failing_root_cause(*args, **kwargs):
        calls.append("root_cause")
        raise RuntimeError("Simulated root cause failure")

    monkeypatch.setattr(
        bug_routes,
        "analyze_root_cause",
        failing_root_cause
    )

    response = client.post(
        "/api/bugs",
        data=valid_bug_data()
    )

    assert response.status_code == 201

    result = response.json()

    assert result["triage_status"] == "completed"
    assert result["log_analysis_status"] == "completed"

    assert result["root_cause_status"] == "failed"
    assert "Simulated root cause failure" in result["root_cause_error"]

    # Later agents must still execute.
    assert result["duplicate_detection_status"] == "completed"
    assert result["remediation_status"] == "completed"

    assert result["orchestration_status"] == "partial"

    # Verify that the partial result is persisted and retrievable.
    bug_id = result["bug_id"]

    retrieved = client.get(f"/api/bugs/{bug_id}")

    assert retrieved.status_code == 200

    stored = retrieved.json()

    assert stored["root_cause_status"] == "failed"
    assert stored["duplicate_detection_status"] == "completed"
    assert stored["remediation_status"] == "completed"
    assert stored["orchestration_status"] == "partial"
