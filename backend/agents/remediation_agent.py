
import json
import os
from typing import Any, Dict, List

from dotenv import load_dotenv
from groq import AsyncGroq

load_dotenv()

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

AGENT_VERSION = "remediation-llm-v1"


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
    if value is None:
        return ""

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)

    return str(value)[:max_length]

def _safe_string_list(value: Any, limit: int = 10) -> List[str]:
    """Normalize model-generated list fields safely."""

    if not isinstance(value, list):
        return []

    return [
        str(item).strip()[:500]
        for item in value[:limit]
        if item is not None and str(item).strip()
    ]
def _prepare_historical_evidence(
    similar_bugs: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Include actual historical resolutions only when populated.
    Descriptions and comments are not treated as verified fixes.
    """

    evidence = []

    for bug in similar_bugs[:5]:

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
            "similarity_score": bug.get(
                "similarity_score", 0.0
            ),
            "description_excerpt": _limit_text(
                bug.get("description"), 700
            ),
            "matched_evidence": _limit_text(
                bug.get("matched_chunk_text"), 700
            ),
            "resolution": resolution,
            "has_verified_resolution": bool(resolution)
        })

    return evidence


def _prepare_duplicate_evidence(
    duplicate_detection: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Prepare duplicate matches without treating them as verified fixes."""

    matches = []

    for match in duplicate_detection.get("matches", [])[:5]:

        matches.append({
            "matching_bug_id": match.get("matching_bug_id", ""),
            "match_type": match.get("match_type", ""),
            "summary": _limit_text(match.get("summary"), 250),
            "component": _limit_text(match.get("component"), 100),
            "match_classification": match.get(
                "match_classification", ""
            ),
            "similarity_score": match.get("similarity_score", 0.0),
            "match_explanation": _limit_text(
                match.get("match_explanation"), 400
            )
        })

    return matches


async def generate_remediation(
    bug_report: Dict[str, Any],
    triage: Dict[str, Any],
    log_analysis: Dict[str, Any],
    root_cause: Dict[str, Any],
    duplicate_detection: Dict[str, Any],
    similar_bugs: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Generate evidence-grounded software fix recommendations.

    Historical evidence is accepted only when the historical
    database contains a non-empty resolution field.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not configured."
        )

    historical_evidence = _prepare_historical_evidence(
        similar_bugs or []
    )

    verified_resolutions = {
        item["historical_bug_id"]: item
        for item in historical_evidence
        if item["historical_bug_id"]
        and item["has_verified_resolution"]
    }

    prompt_data = {
        "submitted_bug": {
            "bug_id": bug_report.get("bug_id", ""),
            "title": _limit_text(bug_report.get("title"), 180),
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

        "triage": triage or {},

        "log_analysis": log_analysis or {},

        "root_cause": {
            "analysis_summary": _limit_text(
                root_cause.get("analysis_summary"), 1000
            ),
            "hypotheses": root_cause.get("hypotheses", [])[:5],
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
                duplicate_detection or {}
            )
        },

        "similar_historical_bugs": historical_evidence
    }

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
6. Similar historical defects and their resolutions, if available.

RECOMMENDATION REQUIREMENTS:

- Generate one or more specific and actionable recommendations.
- Prefer recommendations directly supported by the root cause evidence.
- Identify the affected component or module when the input supports it.
- Do not invent source files, methods, configuration keys, or line numbers.
- Provide ordered implementation steps.
- Include practical validation and regression test steps.
- When multiple technically reasonable approaches exist, explain
  their differences and trade-offs.
- Avoid generic advice such as "debug the code" or "check the logs".
- Do not claim that a recommendation is guaranteed to fix the bug.
- Confidence is an estimated assessment, not a calibrated probability.
- State limitations and assumptions.

EVIDENCE CLASSIFICATION:

Every recommendation must use exactly one evidence_type:

1. historical_evidence:
   Use ONLY when a supplied historical record has a non-empty,
   explicit resolution field. Include that historical bug ID in
   historical_references. The resolution must actually support
   the recommendation.

2. best_practice:
   Use for established software engineering practices that are
   appropriate to the supplied technical evidence.

3. agent_reasoning:
   Use for a technically plausible recommendation inferred from
   the submitted bug and root cause hypotheses, but not directly
   established by a historical fix or a clearly applicable
   established practice.

CRITICAL EVIDENCE RULES:

- Historical descriptions, comments, summaries, and stack traces
  are not verified fixes.
- A duplicate match does not prove that its fix applies to this bug.
- Similarity scores indicate similarity, not solution correctness.
- Never invent historical resolutions, patches, commits, or issue IDs.
- Never label a recommendation historical_evidence unless an actual
  non-empty historical resolution is supplied.
- If no historical resolutions are supplied, use best_practice
  or agent_reasoning.
- Do not cite a historical bug merely because it is similar.
- Historical references must use exact supplied historical bug IDs.
- If a root cause is uncertain, make the recommendation conditional
  and explain what should be confirmed first.
- Do not invent a code change when the available information is
  insufficient. Explain what source code or runtime information
  is needed.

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
      "evidence_type": "historical_evidence, best_practice, or agent_reasoning",
      "historical_references": [
        {
          "historical_bug_id": "exact supplied ID",
          "issue_url": "exact supplied URL",
          "summary": "string",
          "evidence_excerpt": "string",
          "resolution_excerpt": "exact supplied resolution"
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

Return empty arrays when no applicable evidence exists.
"""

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
        max_completion_tokens=1800,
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

    recommendations = result.get("recommendations", [])

    if not isinstance(recommendations, list):
        raise ValueError(
            "Remediation recommendations must be a list."
        )

    allowed_evidence_types = {
        "historical_evidence",
        "best_practice",
        "agent_reasoning"
    }

    normalized_recommendations = []

    for index, recommendation in enumerate(recommendations, 1):

        if not isinstance(recommendation, dict):
            continue

        confidence = float(
            recommendation.get("confidence", 0.0)
        )

        if not 0.0 <= confidence <= 1.0:
            raise ValueError(
                "Recommendation confidence must be between 0 and 1."
            )

        references = recommendation.get(
            "historical_references", []
        )

        if not isinstance(references, list):
            references = []

        # Keep only references backed by an actual database resolution.
        valid_references = []

        for reference in references:

            if not isinstance(reference, dict):
                continue

            bug_id = str(
                reference.get("historical_bug_id", "")
            )

            verified = verified_resolutions.get(bug_id)

            if not verified:
                continue

            # Use database values, not model-generated evidence.
            valid_references.append({
                "historical_bug_id": bug_id,
                "issue_url": verified["issue_url"],
                "summary": verified["summary"],
                "evidence_excerpt": verified["matched_evidence"]
                    or verified["description_excerpt"],
                "resolution_excerpt": verified["resolution"]
            })

        evidence_type = recommendation.get(
            "evidence_type", "agent_reasoning"
        )

        if evidence_type not in allowed_evidence_types:
            evidence_type = "agent_reasoning"

        # The model cannot label an unsupported recommendation
        # as historical evidence.
        if evidence_type == "historical_evidence":
            if valid_references:
                pass
            else:
                evidence_type = "best_practice"

        # A historical reference is retained only when the model
        # explicitly selected historical evidence.
        if evidence_type != "historical_evidence":
            valid_references = []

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
            "historical_references": valid_references,
            "validation_steps": _safe_string_list(
                recommendation.get("validation_steps", [])
            ),
            "confidence": confidence,
            "limitations": _safe_string_list(
                recommendation.get("limitations", [])
            ),
        })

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

    result["analysis_summary"] = _limit_text(
        result.get("analysis_summary"), 1500
    )

    result["recommendations"] = normalized_recommendations
    result["retrieved_evidence"] = retrieved_evidence

    missing_information = result.get(
        "missing_information", []
    )

    if not isinstance(missing_information, list):
        missing_information = []

    result["missing_information"] = [
        str(item)[:500]
        for item in missing_information[:15]
        if str(item).strip()
    ]

    if not verified_resolutions:
        result["missing_information"].append(
            "No similar historical records currently contain "
            "a verified resolution or patch. Recommendations "
            "therefore rely on best practices and agent reasoning."
        )

    result["agent_version"] = AGENT_VERSION

    return result
