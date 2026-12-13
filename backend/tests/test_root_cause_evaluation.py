
import asyncio
import pytest

from agents.root_cause_agent import analyze_root_cause


def make_bug():
    return {
        "bug_id": "BUG-TEST-001",
        "title": "NullPointerException during login",
        "project_name": "Authentication Service",
        "programming_language": "Java",
        "severity": "High",
        "description": "Login fails when the user object is null.",
        "stack_trace": (
            "java.lang.NullPointerException: User object is null\n"
            "\tat com.example.LoginService.authenticate(LoginService.java:42)"
        ),
        "error_logs": "ERROR NullPointerException at LoginService.java:42",
    }


def make_triage():
    return {
        "bug_category": "Functional",
        "severity": "High",
        "priority": "P1",
        "affected_component": "Authentication",
        "confidence": 0.90,
        "reasoning": "Authentication failure identified.",
        "evidence": ["Login failure reported"],
        "missing_information": [],
    }


def make_log_analysis():
    return {
        "exception_type": "NullPointerException",
        "error_message": "User object is null",
        "failure_file": "LoginService.java",
        "failure_class": "LoginService",
        "failure_method": "authenticate",
        "line_number": 42,
        "probable_code_path": ["LoginService.authenticate"],
        "confidence": 0.95,
        "reasoning": "Null reference identified.",
        "evidence": ["NullPointerException at line 42"],
        "missing_information": [],
    }


def make_historical_bugs():
    return [
        {
            "bug_id": "ECLIPSE-1001",
            "summary": "NullPointerException in authentication service",
            "description": "User object was not initialized before use.",
            "resolution": "Initialize and validate user object.",
            "similarity": 0.89,
        }
    ]


def run_root_cause(
    bug_report,
    triage,
    log_analysis,
    similar_bugs,
    verified_resolutions=None,
):
    return asyncio.run(
        analyze_root_cause(
            bug_report=bug_report,
            triage=triage,
            log_analysis=log_analysis,
            similar_bugs=similar_bugs,
            verified_resolutions=verified_resolutions,
        )
    )


def test_root_cause_hypothesis_generation():
    result = run_root_cause(
        make_bug(),
        make_triage(),
        make_log_analysis(),
        [],
    )

    assert isinstance(result, dict)
    assert result.get("hypotheses")
    assert isinstance(result["hypotheses"], list)


def test_root_cause_output_schema():
    result = run_root_cause(
        make_bug(),
        make_triage(),
        make_log_analysis(),
        [],
    )

    assert isinstance(result.get("analysis_summary"), str)
    assert isinstance(result.get("hypotheses"), list)
    assert isinstance(result.get("retrieved_evidence"), list)
    assert isinstance(result.get("missing_information"), list)
    assert result.get("agent_version")


def test_root_cause_with_historical_evidence():
    result = run_root_cause(
        make_bug(),
        make_triage(),
        make_log_analysis(),
        make_historical_bugs(),
    )

    assert isinstance(result, dict)
    assert isinstance(result.get("hypotheses"), list)
    assert isinstance(result.get("retrieved_evidence"), list)


def test_root_cause_with_no_retrieved_evidence():
    result = run_root_cause(
        make_bug(),
        make_triage(),
        make_log_analysis(),
        [],
        verified_resolutions=[],
    )

    assert isinstance(result, dict)
    assert isinstance(result.get("hypotheses"), list)
    assert isinstance(result.get("missing_information"), list)


def test_root_cause_with_verified_resolution():
    verified_resolutions = [
        {
            "resolution_id": 1,
            "bug_id": "BUG-VERIFIED-001",
            "root_cause": "User object was not initialized.",
            "confirmed_fix": "Validate and initialize the user object.",
            "validation_notes": "Confirmed through developer testing.",
            "similarity": 0.92,
        }
    ]

    result = run_root_cause(
        make_bug(),
        make_triage(),
        make_log_analysis(),
        [],
        verified_resolutions=verified_resolutions,
    )

    assert isinstance(result, dict)
    assert isinstance(result.get("hypotheses"), list)


def test_root_cause_confidence_values():
    result = run_root_cause(
        make_bug(),
        make_triage(),
        make_log_analysis(),
        [],
    )

    for hypothesis in result.get("hypotheses", []):
        confidence = hypothesis.get("confidence")

        if confidence is not None:
            assert 0 <= confidence <= 1


def test_root_cause_handles_missing_information():
    bug = make_bug()
    bug["stack_trace"] = ""
    bug["error_logs"] = ""

    log_analysis = make_log_analysis()
    log_analysis["exception_type"] = ""
    log_analysis["failure_file"] = None
    log_analysis["line_number"] = None
    log_analysis["missing_information"] = [
        "Stack trace",
        "Error logs",
    ]

    result = run_root_cause(
        bug,
        make_triage(),
        log_analysis,
        [],
    )

    assert isinstance(result, dict)
    assert isinstance(result.get("missing_information"), list)
