
import agents.duplicate_detection_agent as agent


def make_match(bug_id, score, classification, match_type="submitted"):
    return {
        "matching_bug_id": bug_id,
        "match_type": match_type,
        "summary": f"Test bug {bug_id}",
        "project": "TestProject",
        "component": "Authentication",
        "exception_type": "NullPointerException",
        "error_message": "Unexpected null value",
        "similarity_score": score,
        "match_classification": classification,
        "root_cause": None,
        "resolution_summary": None,
        "match_explanation": "Test match explanation."
    }


def mock_matching_results(monkeypatch, historical, submitted):
    monkeypatch.setattr(
        agent,
        "get_historical_matches",
        lambda bug, top_k: historical
    )

    monkeypatch.setattr(
        agent,
        "get_submitted_bug_matches",
        lambda bug, bug_id, top_k: submitted
    )

def test_known_duplicate(monkeypatch):
    """A match above the duplicate threshold should be a likely duplicate."""

    duplicate = make_match(
        "BUG-OLD001",
        agent.DUPLICATE_THRESHOLD + 0.05,
        "likely_duplicate"
    )

    mock_matching_results(monkeypatch, [], [duplicate])

    result = agent.detect_duplicates(
        {"title": "Login NullPointerException"},
        "BUG-NEW001"
    )

    assert result["duplicate_status"] == "likely_duplicate"
    assert result["is_duplicate"] is True
    assert "BUG-OLD001" in result["matching_bug_ids"]


def test_related_issue(monkeypatch):
    """A match between the thresholds should be a related issue."""

    related = make_match(
        "BUG-OLD002",
        (agent.DUPLICATE_THRESHOLD + agent.RELATED_THRESHOLD) / 2,
        "related_issue"
    )

    mock_matching_results(monkeypatch, [related], [])

    result = agent.detect_duplicates(
        {"title": "Login authentication failure"},
        "BUG-NEW002"
    )

    assert result["duplicate_status"] == "related_issue"
    assert result["is_duplicate"] is False
    assert "BUG-OLD002" in result["matching_bug_ids"]


def test_unrelated_bug(monkeypatch):
    """No qualifying matches should produce new_unmatched."""

    mock_matching_results(monkeypatch, [], [])

    result = agent.detect_duplicates(
        {"title": "Unrelated database connection issue"},
        "BUG-NEW003"
    )

    assert result["duplicate_status"] == "new_unmatched"
    assert result["is_duplicate"] is False
    assert result["matching_bug_ids"] == []
    assert result["matches"] == []


def test_duplicate_takes_priority_over_related(monkeypatch):
    """A duplicate match should take priority over related matches."""

    related = make_match(
        "BUG-OLD004",
        agent.RELATED_THRESHOLD + 0.05,
        "related_issue"
    )

    duplicate = make_match(
        "BUG-OLD005",
        agent.DUPLICATE_THRESHOLD + 0.05,
        "likely_duplicate",
        "historical"
    )

    mock_matching_results(
        monkeypatch,
        [related],
        [duplicate]
    )

    result = agent.detect_duplicates(
        {"title": "Payment processing failure"},
        "BUG-NEW004"
    )

    assert result["duplicate_status"] == "likely_duplicate"
    assert result["is_duplicate"] is True
    assert result["matching_bug_ids"][0] == "BUG-OLD005"


def test_top_k_ranking(monkeypatch):
    """Matches should be sorted by similarity and limited to top_k."""

    matches = [
        make_match("BUG-A", 0.85, "likely_duplicate"),
        make_match("BUG-B", 0.90, "likely_duplicate"),
        make_match("BUG-C", 0.87, "likely_duplicate"),
    ]

    mock_matching_results(monkeypatch, [], matches)

    result = agent.detect_duplicates(
        {"title": "Repeated application crash"},
        "BUG-NEW005",
        top_k=2
    )

    assert len(result["matches"]) == 2
    assert result["matching_bug_ids"] == ["BUG-B", "BUG-C"]
    assert (
        result["matches"][0]["similarity_score"]
        >= result["matches"][1]["similarity_score"]
    )


def test_duplicate_threshold_boundary():
    """Verify classification exactly at the configured thresholds."""

    assert (
        agent.classify_score(agent.DUPLICATE_THRESHOLD)
        == "likely_duplicate"
    )

    assert (
        agent.classify_score(agent.RELATED_THRESHOLD)
        == "related_issue"
    )

    assert (
        agent.classify_score(agent.RELATED_THRESHOLD - 0.01)
        is None
    )


def test_exception_extraction():
    """Verify extraction of fully qualified exception names."""

    text = (
        "Application failed with "
        "java.lang.NullPointerException"
    )

    assert (
        agent.extract_exception(text)
        == "java.lang.NullPointerException"
    )
