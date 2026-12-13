
import json
import math
import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from groq import AsyncGroq

load_dotenv()

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

AGENT_VERSION = "remediation-llm-v2"


def _extract_json(response_text: str) -> Dict[str, Any]:
    """Extract a JSON object from the model response."""

    text = response_text.strip()

    if text.startswith("```"):
        text = text.split("\n", 1)[-1]

        if text.endswith("```"):
            text = text[:-3].strip()

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("The model did not return a JSON object.")

    return json.loads(text[start:end + 1])


def _limit_text(value: Any, max_length: int) -> str:
    """Convert a value to a bounded string."""

    if value is None:
        return ""

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)

    return str(value)[:max_length]


def _safe_string_list(
    value: Any,
    limit: int = 10
) -> List[str]:
    """Normalize model-generated list fields safely."""

    if not isinstance(value, list):
        return []

    return [
        str(item).strip()[:500]
        for item in value[:limit]
        if item is not None and str(item).strip()
    ]


def _safe_similarity_score(value: Any) -> float:
    """Return a finite similarity score between 0 and 1."""

    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0

    if not math.isfinite(score):
        return 0.0

    return max(0.0, min(1.0, score))


def _prepare_historical_evidence(
    similar_bugs: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Include historical resolutions only when the historical
    database contains a non-empty resolution field.

    Descriptions, comments and stack traces are not treated
    as verified fixes.
    """

    evidence = []

    for bug in (similar_bugs or [])[:5]:

        if not isinstance(bug, dict):
            continue

        resolution = _limit_text(
            bug.get("resolution"), 1500
        ).strip()

        evidence.append({
            "historical_bug_id": _limit_text(
                bug.get("historical_bug_id"), 60
            ),
            "issue_url": _limit_text(
                bug.get("issue_url"), 500
            ),
            "summary": _limit_text(
                bug.get("summary"), 300
            ),
            "component": _limit_text(
                bug.get("component"), 120
            ),
            "similarity_score": _safe_similarity_score(
                bug.get("similarity_score", 0.0)
            ),
            "description_excerpt": _limit_text(
                bug.get("description"), 700
            ),
            "matched_evidence": _limit_text(
                bug.get("matched_chunk_text"), 700
            ),
            "resolution": resolution,
            "has_historical_resolution": bool(resolution),
            "has_verified_resolution": bool(resolution)
        })

    return evidence


def _prepare_duplicate_evidence(
    duplicate_detection: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Prepare duplicate matches without treating them as verified fixes."""

    matches = []

    if not isinstance(duplicate_detection, dict):
        return matches

    for match in duplicate_detection.get("matches", [])[:5]:

        if not isinstance(match, dict):
            continue

        matches.append({
            "matching_bug_id": match.get(
                "matching_bug_id", ""
            ),
            "match_type": match.get(
                "match_type", ""
            ),
            "summary": _limit_text(
                match.get("summary"), 250
            ),
            "component": _limit_text(
                match.get("component"), 100
            ),
            "match_classification": match.get(
                "match_classification", ""
            ),
            "similarity_score": _safe_similarity_score(
                match.get("similarity_score", 0.0)
            ),
            "match_explanation": _limit_text(
                match.get("match_explanation"), 400
            )
        })

    return matches


def _prepare_verified_resolutions(
    verified_resolutions: Optional[List[Dict[str, Any]]]
) -> List[Dict[str, Any]]:
    """
    Accept only structurally complete records supplied by
    the approved verified-resolution retrieval mechanism.

    The retrieval layer is responsible for checking approval,
    developer confirmation and index status.
    """

    trusted_resolutions = []

    for item in (verified_resolutions or [])[:5]:

        if not isinstance(item, dict):
            continue

        resolution_id = _limit_text(
            item.get("resolution_id"), 80
        ).strip()

        bug_id = _limit_text(
            item.get("bug_id"), 80
        ).strip()

        root_cause = _limit_text(
            item.get("root_cause"), 500
        ).strip()

        confirmed_fix = _limit_text(
            item.get("confirmed_fix"), 1500
        ).strip()

        if not all([
            resolution_id,
            bug_id,
            root_cause,
            confirmed_fix
        ]):
            continue

        trusted_resolutions.append({
            "resolution_id": resolution_id,
            "bug_id": bug_id,
            "root_cause": root_cause,
            "confirmed_fix": confirmed_fix,
            "validation_notes": _limit_text(
                item.get("validation_notes"), 700
            ),
            "developer_name": _limit_text(
                item.get("developer_name"), 120
            ),
            "similarity_score": _safe_similarity_score(
                item.get("similarity_score", 0.0)
            )
        })

    return trusted_resolutions


async def generate_remediation(
    bug_report: Dict[str, Any],
    triage: Dict[str, Any],
    log_analysis: Dict[str, Any],
    root_cause: Dict[str, Any],
    duplicate_detection: Dict[str, Any],
    similar_bugs: List[Dict[str, Any]],
    verified_resolutions: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Generate evidence-grounded software fix recommendations.

    Evidence sources are kept separate:

    1. Historical resolutions:
       Explicit resolution values from the historical dataset.

    2. Verified resolutions:
       Approved, developer-confirmed fixes retrieved from
       the verified-resolution knowledge base.

    3. Best practices:
       Established software engineering practices.

    4. Agent reasoning:
       Recommendations inferred from the supplied bug evidence.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not configured."
        )

    bug_report = bug_report or {}
    triage = triage or {}
    log_analysis = log_analysis or {}
    root_cause = root_cause or {}
    duplicate_detection = duplicate_detection or {}

    # ---------------------------------------------------------
    # 1. Prepare historical evidence
    # ---------------------------------------------------------

    historical_evidence = _prepare_historical_evidence(
        similar_bugs or []
    )

    # Only historical records with an actual resolution
    # can support historical_evidence recommendations.
    historical_resolutions = {
        item["historical_bug_id"]: item
        for item in historical_evidence
        if item["historical_bug_id"]
        and item["has_historical_resolution"]
    }

    # ---------------------------------------------------------
    # 2. Prepare approved verified resolutions
    # ---------------------------------------------------------

    trusted_verified_resolutions = _prepare_verified_resolutions(
        verified_resolutions
    )

    verified_resolution_map = {
        item["resolution_id"]: item
        for item in trusted_verified_resolutions
    }

    # ---------------------------------------------------------
    # 3. Prepare model input
    # ---------------------------------------------------------

    prompt_data = {
        "submitted_bug": {
            "bug_id": bug_report.get("bug_id", ""),
            "title": _limit_text(
                bug_report.get("title"), 180
            ),
            "project_name": _limit_text(
                bug_report.get("project_name"), 100
            ),
            "programming_language": _limit_text(
                bug_report.get("programming_language"), 80
            ),
            "description": _limit_text(
                bug_report.get("description"), 1500
            ),
            "stack_trace": _limit_text(
                bug_report.get("stack_trace"), 2000
            ),
            "error_logs": _limit_text(
                bug_report.get("error_logs"), 2000
            )
        },

        "triage": triage,

        "log_analysis": log_analysis,

        "root_cause": {
            "analysis_summary": _limit_text(
                root_cause.get("analysis_summary"), 1000
            ),
            "hypotheses": root_cause.get(
                "hypotheses", []
            )[:5],
            "missing_information": root_cause.get(
                "missing_information", []
            )
        },

        "duplicate_detection": {
            "duplicate_status": duplicate_detection.get(
                "duplicate_status", "new_unmatched"
            ),
            "is_duplicate": duplicate_detection.get(
                "is_duplicate", False
            ),
            "matches": _prepare_duplicate_evidence(
                duplicate_detection
            )
        },

        "similar_historical_bugs": historical_evidence,

        "approved_verified_resolutions": (
            trusted_verified_resolutions
        )
    }

    # ---------------------------------------------------------
    # 4. Remediation system prompt
    # ---------------------------------------------------------

    system_prompt = """
You are a Software Remediation and Fix Recommendation Agent.

Your task is to recommend practical, technically appropriate
fixes for the submitted software bug.

Use the supplied information:
1. Submitted bug report.
2. Triage analysis.
3. Log analysis.
4. Root cause hypotheses.
5. Duplicate detection results.
6. Similar historical defects and their resolutions.
7. Approved developer-confirmed verified resolutions.

RECOMMENDATION REQUIREMENTS:

- Generate specific and actionable recommendations.
- Prefer recommendations supported by root cause evidence.
- Identify the affected component or module when supported.
- Do not invent source files, methods, configuration keys,
  patches, commits or line numbers.
- Provide ordered implementation steps.
- Include practical validation and regression test steps.
- Explain trade-offs when multiple approaches exist.
- Avoid generic advice such as "debug the code".
- Do not claim that a recommendation is guaranteed to fix
  the submitted bug.
- Confidence is an estimated assessment, not a calibrated
  probability.
- State limitations and assumptions.

EVIDENCE CLASSIFICATION:

Every recommendation must use exactly one evidence_type:

1. historical_evidence:
   Use ONLY when a supplied historical record contains a
   non-empty explicit resolution field.
   Include its exact historical_bug_id in historical_references.

2. verified_resolution:
   Use ONLY when a supplied approved developer-confirmed
   resolution directly supports the recommendation.
   Include its exact resolution_id in
   verified_resolution_references.

3. best_practice:
   Use for established software engineering practices
   appropriate to the supplied technical evidence.

4. agent_reasoning:
   Use for a technically plausible recommendation inferred
   from the submitted bug and root cause hypotheses, but
   not directly established by historical or verified evidence.

VERIFIED RESOLUTION RULES:

- approved_verified_resolutions contains the trusted
  verified-resolution records available to you.
- A verified resolution must have a resolution_id,
  bug_id, root_cause and confirmed_fix.
- Include only exact supplied resolution IDs.
- Never invent a resolution ID, bug ID, confirmed fix
  or validation note.
- A similarity score indicates similarity, not correctness.
- Explain why the verified fix is relevant to the current bug.
- Treat a confirmed fix as evidence, not an automatic
  instruction to apply the same change.
- Do not use verified_resolution when no applicable
  verified resolution is supplied.

HISTORICAL EVIDENCE RULES:

- Historical descriptions, comments, summaries and stack
  traces are not verified fixes.
- A duplicate match does not prove that its fix applies.
- Never invent historical resolutions, patches, commits
  or issue IDs.
- Never label a recommendation historical_evidence unless
  an actual non-empty historical resolution is supplied.
- Historical references must use exact supplied IDs.
- Historical and verified references must never be
  interchanged.

GENERAL SAFETY RULES:

- If a root cause is uncertain, make the recommendation
  conditional and explain what must be confirmed first.
- Do not invent a code change when information is insufficient.
- Explain what source code or runtime information is needed.
- Return empty arrays when no applicable evidence exists.

Return ONLY valid JSON in this structure:

{
  "analysis_summary": "string",
  "recommendations": [
    {
      "recommendation_id": "REC-001",
      "title": "string",
      "approach": "string",
      "affected_component": "string or null",
      "affected_module": "string or null",
      "implementation_steps": ["string"],
      "evidence_type": "historical_evidence, verified_resolution, best_practice, or agent_reasoning",
      "historical_references": [
        {
          "historical_bug_id": "exact supplied ID",
          "issue_url": "exact supplied URL",
          "summary": "string",
          "evidence_excerpt": "string",
          "resolution_excerpt": "exact supplied resolution"
        }
      ],
      "verified_resolution_references": [
        {
          "resolution_id": "exact supplied resolution ID",
          "bug_id": "exact supplied bug ID",
          "confirmed_fix": "exact supplied confirmed fix",
          "validation_notes": "exact supplied validation notes",
          "developer_name": "exact supplied developer name"
        }
      ],
      "validation_steps": ["string"],
      "confidence": 0.0,
      "limitations": ["string"]
    }
  ],
  "retrieved_evidence": [
    {
      "historical_bug_id": "string",
      "issue_url": "string",
      "summary": "string",
      "evidence_excerpt": "string",
      "resolution_excerpt": "string"
    }
  ],
  "missing_information": ["string"]
}

Return valid JSON only.
"""

    # ---------------------------------------------------------
    # 5. Call Groq
    # ---------------------------------------------------------

    client = AsyncGroq(api_key=api_key)

    response = await client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": json.dumps(
                    prompt_data,
                    ensure_ascii=False
                )
            }
        ],
        temperature=0.2,
        max_completion_tokens=2200,
        response_format={"type": "json_object"}
    )

    response_text = (
        response.choices[0].message.content or ""
    )

    try:
        result = _extract_json(response_text)

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Groq returned invalid remediation JSON: {exc}"
        ) from exc

    if not isinstance(result, dict):
        raise ValueError(
            "Remediation response must be a JSON object."
        )

    # ---------------------------------------------------------
    # 6. Validate model recommendations
    # ---------------------------------------------------------

    recommendations = result.get("recommendations", [])

    if not isinstance(recommendations, list):
        raise ValueError(
            "Remediation recommendations must be a list."
        )

    allowed_evidence_types = {
        "historical_evidence",
        "verified_resolution",
        "best_practice",
        "agent_reasoning"
    }

    normalized_recommendations = []

    for index, recommendation in enumerate(
        recommendations, 1
    ):

        if not isinstance(recommendation, dict):
            continue

        try:
            confidence = float(
                recommendation.get("confidence", 0.0)
            )
        except (TypeError, ValueError):
            confidence = 0.0

        if not math.isfinite(confidence):
            confidence = 0.0

        if not 0.0 <= confidence <= 1.0:
            raise ValueError(
                "Recommendation confidence must be between 0 and 1."
            )

        evidence_type = recommendation.get(
            "evidence_type", "agent_reasoning"
        )

        if evidence_type not in allowed_evidence_types:
            evidence_type = "agent_reasoning"

        # -----------------------------------------------------
        # 6A. Validate historical references
        # -----------------------------------------------------

        historical_references = recommendation.get(
            "historical_references", []
        )

        if not isinstance(historical_references, list):
            historical_references = []

        valid_historical_references = []

        for reference in historical_references:

            if not isinstance(reference, dict):
                continue

            historical_id = str(
                reference.get("historical_bug_id", "")
            ).strip()

            trusted_record = historical_resolutions.get(
                historical_id
            )

            if not trusted_record:
                continue

            # Use trusted historical database/retrieval values,
            # never model-generated evidence values.
            valid_historical_references.append({
                "historical_bug_id": historical_id,
                "issue_url": trusted_record["issue_url"],
                "summary": trusted_record["summary"],
                "evidence_excerpt": (
                    trusted_record["matched_evidence"]
                    or trusted_record["description_excerpt"]
                ),
                "resolution_excerpt": (
                    trusted_record["resolution"]
                )
            })

        # -----------------------------------------------------
        # 6B. Validate verified-resolution references
        # -----------------------------------------------------

        verified_references = recommendation.get(
            "verified_resolution_references", []
        )

        if not isinstance(verified_references, list):
            verified_references = []

        valid_verified_references = []

        for reference in verified_references:

            if not isinstance(reference, dict):
                continue

            resolution_id = str(
                reference.get("resolution_id", "")
            ).strip()

            trusted_record = verified_resolution_map.get(
                resolution_id
            )

            if not trusted_record:
                continue

            # Use only values supplied by trusted retrieval.
            valid_verified_references.append({
                "resolution_id": trusted_record["resolution_id"],
                "bug_id": trusted_record["bug_id"],
                "confirmed_fix": trusted_record["confirmed_fix"],
                "validation_notes": trusted_record["validation_notes"],
                "developer_name": trusted_record["developer_name"]
            })

        # -----------------------------------------------------
        # 6C. Enforce evidence classification
        # -----------------------------------------------------

        if evidence_type == "historical_evidence":

            if not valid_historical_references:
                evidence_type = "best_practice"

        elif evidence_type == "verified_resolution":

            if not valid_verified_references:
                evidence_type = "best_practice"

        # Do not attach references from an evidence category
        # that the recommendation did not select.
        if evidence_type != "historical_evidence":
            valid_historical_references = []

        if evidence_type != "verified_resolution":
            valid_verified_references = []

        # -----------------------------------------------------
        # 6D. Normalize recommendation
        # -----------------------------------------------------

        recommendation_id = str(
            recommendation.get(
                "recommendation_id",
                f"REC-{index:03d}"
            )
        )

        normalized_recommendations.append({
            "recommendation_id": recommendation_id,

            "title": _limit_text(
                recommendation.get("title"), 200
            ),

            "approach": _limit_text(
                recommendation.get("approach"), 1200
            ),

            "affected_component": recommendation.get(
                "affected_component"
            ),

            "affected_module": recommendation.get(
                "affected_module"
            ),

            "implementation_steps": _safe_string_list(
                recommendation.get("implementation_steps", [])
            ),

            "evidence_type": evidence_type,

            "historical_references": (
                valid_historical_references
            ),

            "verified_resolution_references": (
                valid_verified_references
            ),

            "validation_steps": _safe_string_list(
                recommendation.get("validation_steps", [])
            ),

            "confidence": confidence,

            "limitations": _safe_string_list(
                recommendation.get("limitations", [])
            )
        })

    # ---------------------------------------------------------
    # 7. Prepare retrieved historical evidence
    # ---------------------------------------------------------

    retrieved_evidence = []

    for item in historical_evidence:

        retrieved_evidence.append({
            "historical_bug_id": item["historical_bug_id"],
            "issue_url": item["issue_url"],
            "summary": item["summary"],
            "evidence_excerpt": (
                item["matched_evidence"]
                or item["description_excerpt"]
            ),
            "resolution_excerpt": item["resolution"]
        })

    # ---------------------------------------------------------
    # 8. Prepare retrieved verified resolutions
    # ---------------------------------------------------------

    retrieved_verified_resolutions = []

    for item in trusted_verified_resolutions:

        retrieved_verified_resolutions.append({
            "resolution_id": item["resolution_id"],
            "bug_id": item["bug_id"],
            "root_cause": item["root_cause"],
            "confirmed_fix": item["confirmed_fix"],
            "validation_notes": item["validation_notes"],
            "developer_name": item["developer_name"],
            "similarity_score": item["similarity_score"]
        })

    # ---------------------------------------------------------
    # 9. Normalize final response
    # ---------------------------------------------------------

    result["analysis_summary"] = _limit_text(
        result.get("analysis_summary"), 1500
    )

    result["recommendations"] = normalized_recommendations

    result["retrieved_evidence"] = retrieved_evidence

    result["retrieved_verified_resolutions"] = (
        retrieved_verified_resolutions
    )

    missing_information = result.get(
        "missing_information", []
    )

    if not isinstance(missing_information, list):
        missing_information = []

    normalized_missing_information = [
        str(item)[:500]
        for item in missing_information[:15]
        if item is not None and str(item).strip()
    ]

    # Explain when no verified resolution is available.
    # Explain when no similar historical records are available.
    if not historical_evidence:
        normalized_missing_information.append(
            "No similar historical records were retrieved."
        )

    elif not historical_resolutions:
        normalized_missing_information.append(
            "Similar historical records were retrieved, but none "
            "contained an explicit historical resolution."
        )

# Explain when no approved verified resolution is available.
    if not trusted_verified_resolutions:
        normalized_missing_information.append(
            "No approved developer-confirmed verified resolutions "
            "were retrieved. Recommendations therefore rely on "
            "historical evidence, best practices or agent reasoning."
        )
        

    result["missing_information"] = (
        normalized_missing_information
    )

    result["agent_version"] = AGENT_VERSION

    return result
