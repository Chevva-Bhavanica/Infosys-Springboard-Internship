
import pytest

from agents.triage_agent import triage_bug


def make_bug(
    title,
    description,
    severity="Medium",
    programming_language="Python",
    stack_trace="",
    error_logs=""
):
    return {
        "title": title,
        "description": description,
        "severity": severity,
        "programming_language": programming_language,
        "stack_trace": stack_trace,
        "error_logs": error_logs,
    }


def test_functional_bug_classification():
    bug = make_bug(
        "Login button not working",
        "Users cannot log in after entering valid credentials.",
        severity="High"
    )

    result = triage_bug(bug)

    assert result.bug_category
    assert result.severity
    assert result.priority
    assert result.affected_component
    assert 0 <= result.confidence <= 1


def test_security_bug_classification():
    bug = make_bug(
        "SQL injection vulnerability",
        "Application allows SQL injection through the login input.",
        severity="Critical"
    )

    result = triage_bug(bug)

    assert result.bug_category.lower() == "security"
    assert result.severity
    assert result.priority


def test_performance_bug_classification():
    bug = make_bug(
        "Slow application response",
        "API requests take 30 seconds to complete under normal load.",
        severity="High"
    )

    result = triage_bug(bug)

    assert result.bug_category
    assert result.severity
    assert result.priority


def test_reported_severity_is_preserved():
    bug = make_bug(
        "Application crash",
        "Application crashes when opening the dashboard.",
        severity="Critical"
    )

    result = triage_bug(bug)

    assert result.reported_severity == "Critical"


def test_missing_information_detection():
    bug = make_bug(
        "Application issue",
        "The application is not working properly.",
        severity="Medium"
    )

    result = triage_bug(bug)

    assert isinstance(result.missing_information, list)
    assert isinstance(result.evidence, list)
    assert result.confidence >= 0
    assert result.confidence <= 1


def test_triage_output_schema():
    bug = make_bug(
        "Database connection failure",
        "Application cannot connect to the database.",
        severity="High",
        programming_language="Java",
        stack_trace="java.sql.SQLException: Connection refused"
    )

    result = triage_bug(bug)

    assert result.bug_category
    assert result.severity
    assert result.priority
    assert result.affected_component
    assert isinstance(result.reasoning, str)
    assert isinstance(result.evidence, list)
    assert isinstance(result.missing_information, list)
    assert result.agent_version


@pytest.mark.parametrize(
    "severity",
    ["Low", "Medium", "High", "Critical"]
)
def test_supported_reported_severities(severity):
    bug = make_bug(
        "Application error",
        "Unexpected application behavior.",
        severity=severity
    )

    result = triage_bug(bug)

    assert result.reported_severity == severity
    assert result.confidence >= 0
    assert result.confidence <= 1


def test_triage_handles_nodejs_bug():
    bug = make_bug(
        "Node.js API failure",
        "API returns an internal server error.",
        severity="High",
        programming_language="JavaScript",
        stack_trace="TypeError: Cannot read properties of undefined"
    )

    result = triage_bug(bug)

    assert result.bug_category
    assert result.severity
    assert result.affected_component
