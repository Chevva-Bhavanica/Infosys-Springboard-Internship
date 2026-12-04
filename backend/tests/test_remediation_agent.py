
import pytest
@pytest.fixture
def anyio_backend():
    return "asyncio"
from unittest.mock import AsyncMock, patch, MagicMock

from agents.remediation_agent import (
    generate_remediation,
    _prepare_historical_evidence,
    _safe_string_list,
)


def make_response(result):
    response = MagicMock()
    response.choices[0].message.content = __import__("json").dumps(result)
    return response


def make_recommendation(**overrides):
    recommendation = {
        "recommendation_id": "REC-001",
        "title": "Handle null pointer safely",
        "approach": "Validate the object before accessing its properties.",
        "affected_component": "Authentication",
        "affected_module": "LoginService",
        "implementation_steps": [
            "Identify the nullable object.",
            "Add a null check.",
            "Add regression tests."
        ],
        "evidence_type": "best_practice",
        "historical_references": [],
        "validation_steps": [
            "Test valid login.",
            "Test missing object."
        ],
        "confidence": 0.85,
        "limitations": []
    }
    recommendation.update(overrides)
    return recommendation


@pytest.fixture
def bug_inputs():
    return {
        "bug_report": {
            "bug_id": "BUG-TEST001",
            "title": "Login NullPointerException",
            "project_name": "TestProject",
            "programming_language": "Java",
            "description": "Login fails with a null pointer exception.",
            "stack_trace": "NullPointerException at LoginService.java:42",
            "error_logs": "NullPointerException"
        },
        "triage": {"bug_category": "Functional"},
        "log_analysis": {"exception_type": "NullPointerException"},
        "root_cause": {
            "analysis_summary": "Possible null object access.",
            "hypotheses": [],
            "missing_information": []
        },
        "duplicate_detection": {
            "duplicate_status": "new_unmatched",
            "is_duplicate": False,
            "matches": []
        },
        "similar_bugs": []
    }


def test_safe_string_list():
    assert _safe_string_list(["Step 1", "Step 2"]) == [
        "Step 1", "Step 2"
    ]
    assert _safe_string_list("Invalid string") == []
    assert _safe_string_list(None) == []


def test_historical_evidence_empty_resolution():
    evidence = _prepare_historical_evidence([
        {
            "historical_bug_id": "169939",
            "summary": "Similar null pointer bug",
            "description": "A null pointer occurred.",
            "resolution": ""
        }
    ])

    assert len(evidence) == 1
    assert evidence[0]["has_verified_resolution"] is False


def test_historical_evidence_populated_resolution():
    evidence = _prepare_historical_evidence([
        {
            "historical_bug_id": "TEST-100",
            "summary": "Null pointer issue",
            "description": "Object was null.",
            "resolution": "Added null validation."
        }
    ])

    assert evidence[0]["has_verified_resolution"] is True
    assert evidence[0]["resolution"] == "Added null validation."


@pytest.mark.anyio
async def test_no_historical_resolution_not_claimed(
    bug_inputs
):
    result = {
        "analysis_summary": "A null check may prevent this failure.",
        "recommendations": [
            make_recommendation(
                evidence_type="historical_evidence",
                historical_references=[
                    {"historical_bug_id": "169939"}
                ]
            )
        ],
        "retrieved_evidence": [],
        "missing_information": []
    }

    with patch(
        "agents.remediation_agent.AsyncGroq"
    ) as mock_groq:

        mock_client = mock_groq.return_value
        mock_client.chat.completions.create = AsyncMock(
            return_value=make_response(result)
        )

        with patch.dict(
            "os.environ",
            {"GROQ_API_KEY": "test-key"}
        ):
            output = await generate_remediation(
                **bug_inputs
            )

    recommendation = output["recommendations"][0]

    assert recommendation["evidence_type"] == "best_practice"
    assert recommendation["historical_references"] == []
    assert any(
        "No similar historical records" in item
        for item in output["missing_information"]
    )


@pytest.mark.anyio
async def test_verified_resolution_reference(
    bug_inputs
):
    bug_inputs["similar_bugs"] = [
        {
            "historical_bug_id": "TEST-100",
            "issue_url": "https://example.com/TEST-100",
            "summary": "Null pointer issue",
            "description": "Object was null.",
            "matched_chunk_text": "Null pointer in login.",
            "resolution": "Added null validation.",
            "similarity_score": 0.91
        }
    ]

    result = {
        "analysis_summary": "Historical fix is relevant.",
        "recommendations": [
            make_recommendation(
                evidence_type="historical_evidence",
                historical_references=[
                    {
                        "historical_bug_id": "TEST-100",
                        "resolution_excerpt": "Invented model text"
                    }
                ]
            )
        ],
        "retrieved_evidence": [],
        "missing_information": []
    }

    with patch(
        "agents.remediation_agent.AsyncGroq"
    ) as mock_groq:

        mock_client = mock_groq.return_value
        mock_client.chat.completions.create = AsyncMock(
            return_value=make_response(result)
        )

        with patch.dict(
            "os.environ",
            {"GROQ_API_KEY": "test-key"}
        ):
            output = await generate_remediation(
                **bug_inputs
            )

    recommendation = output["recommendations"][0]

    assert recommendation["evidence_type"] == "historical_evidence"
    assert len(recommendation["historical_references"]) == 1

    reference = recommendation["historical_references"][0]

    assert reference["historical_bug_id"] == "TEST-100"
    assert reference["resolution_excerpt"] == "Added null validation."


@pytest.mark.anyio
async def test_invalid_confidence_rejected(
    bug_inputs
):
    result = {
        "analysis_summary": "Invalid confidence test.",
        "recommendations": [
            make_recommendation(confidence=1.5)
        ],
        "retrieved_evidence": [],
        "missing_information": []
    }

    with patch(
        "agents.remediation_agent.AsyncGroq"
    ) as mock_groq:

        mock_client = mock_groq.return_value
        mock_client.chat.completions.create = AsyncMock(
            return_value=make_response(result)
        )

        with patch.dict(
            "os.environ",
            {"GROQ_API_KEY": "test-key"}
        ):
            with pytest.raises(ValueError):
                await generate_remediation(
                    **bug_inputs
                )
