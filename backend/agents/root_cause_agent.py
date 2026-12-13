
import re
import json
import os
from typing import Dict, Any, List, Optional

from dotenv import load_dotenv
from groq import AsyncGroq

load_dotenv()

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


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
        raise ValueError(
            "The model did not return a JSON object."
        )

    return json.loads(text[start:end + 1])


def _limit_text(value: Any, max_length: int) -> str:
    """Limit text length before sending it to the LLM."""

    if value is None:
        return ""

    return str(value)[:max_length]


def _prepare_bug_report(
    bug_report: Dict[str, Any]
) -> Dict[str, Any]:
    """Keep only relevant submitted bug information."""

    return {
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
        "severity": bug_report.get("severity", ""),
        "description": _limit_text(
            bug_report.get("description"), 1500
        ),
        "stack_trace": _limit_text(
            bug_report.get("stack_trace"), 2500
        ),
        "error_logs": _limit_text(
            bug_report.get("error_logs"), 2500
        ),
    }


def _prepare_historical_bugs(
    similar_bugs: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Prepare a compact historical evidence context."""

    historical_context = []

    for bug in similar_bugs[:3]:

        chunk_text = bug.get("matched_chunk_text", "")

        evidence_excerpt = (
            chunk_text
            if chunk_text
            else bug.get("description", "")
        )

        historical_context.append({
            "historical_bug_id": _limit_text(
                bug.get("historical_bug_id"), 50
            ),
            "summary": _limit_text(
                bug.get("summary"), 300
            ),
            "component": _limit_text(
                bug.get("component"), 100
            ),
            "matched_chunk_type": _limit_text(
                bug.get("matched_chunk_type"), 50
            ),
            "evidence_excerpt": _limit_text(
                evidence_excerpt, 1000
            ),
            "similarity_score": bug.get(
                "similarity_score", 0.0
            ),
            "status": bug.get("status", ""),
        })

    return historical_context


async def analyze_root_cause(
    bug_report: Dict[str, Any],
    triage: Dict[str, Any],
    log_analysis: Dict[str, Any],
    similar_bugs: List[Dict[str, Any]],
    verified_resolutions: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Generate evidence-grounded root cause hypotheses."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not configured."
        )

    client = AsyncGroq(api_key=api_key)

    prompt_data = {
        "submitted_bug": _prepare_bug_report(bug_report),

        "triage_analysis": {
            "bug_category": triage.get("bug_category", ""),
            "severity": triage.get("severity", ""),
            "priority": triage.get("priority", ""),
            "affected_component": triage.get(
                "affected_component", ""
            ),
            "reasoning": _limit_text(
                triage.get("reasoning"), 500
            ),
            "evidence": triage.get("evidence", [])[:5],
        },

        "log_analysis": {
            "exception_type": log_analysis.get(
                "exception_type", ""
            ),
            "error_message": _limit_text(
                log_analysis.get("error_message"), 500
            ),
            "failure_file": log_analysis.get(
                "failure_file", ""
            ),
            "failure_class": log_analysis.get(
                "failure_class", ""
            ),
            "failure_method": log_analysis.get(
                "failure_method", ""
            ),
            "line_number": log_analysis.get("line_number"),
            "probable_code_path": _limit_text(
                log_analysis.get("probable_code_path"), 500
            ),
            "reasoning": _limit_text(
                log_analysis.get("reasoning"), 500
            ),
        },

                "similar_historical_bugs": _prepare_historical_bugs(
            similar_bugs
        ),

        "verified_resolutions": [
            {
                "resolution_id": item.get("resolution_id"),
                "bug_id": item.get("bug_id"),
                "root_cause": _limit_text(
                    item.get("root_cause"), 500
                ),
                "confirmed_fix": _limit_text(
                    item.get("confirmed_fix"), 1000
                ),
                "validation_notes": _limit_text(
                    item.get("validation_notes"), 500
                ),
                "similarity_score": item.get(
                    "similarity_score", 0.0
                ),
                "developer_name": item.get("developer_name"),
            }
            for item in (verified_resolutions or [])[:5]
        ],
    }

    system_prompt = """
You are a Software Root Cause Analysis Agent.

Analyze the submitted software bug using:
1. Submitted bug report.
2. Triage Agent output.
3. Log Analysis Agent output.
4. Retrieved historical defect evidence.
5. Approved, developer-confirmed verified resolutions.

Requirements:
- Generate one or more plausible root cause hypotheses.
- Use only the information supplied.
- Distinguish current bug evidence from historical evidence.
- Historical descriptions and comments are observations,
  not verified fixes or confirmed root causes.
- Never claim a historical issue was resolved unless
  the supplied information explicitly proves this.
- Verified resolutions are separately supplied records that
  have been developer-confirmed and approved.
- Use verified resolutions as supporting evidence when relevant,
  but do not assume their fixes apply to the current bug.
- Never invent resolution IDs, bug IDs, confirmed fixes,
  validation results, or developer names.
- Similarity scores indicate textual similarity, not proof
  of a shared root cause.
- Do not mix verified resolutions with historical bug records.
- Verified evidence will be added to the final output from
  trusted retrieval records; do not fabricate verified evidence.
- Similarity scores indicate textual similarity, not
  proof of a shared root cause.
- Never invent files, methods, line numbers, or code behavior.
- State assumptions and missing information.
- Confidence is an estimated assessment, not a calibrated probability.
- Keep the response concise and technically specific.

IMPORTANT MISSING INFORMATION RULES:

- Identify information needed to confirm or reject each hypothesis.
- If a stack trace identifies a failure location but source code
  is unavailable, explicitly request the relevant source code
  around the reported failure line.
- For NullPointerException, request the identity of the null
  reference and the values returned by relevant method calls.
- If dependency injection is proposed as a hypothesis, request
  relevant injection annotations and bean configuration.
- If the bug report lacks reproduction steps, request them.
- If historical matches are weak or from unrelated components,
  state that they do not establish the current root cause.
- Do not return an empty missing_information list when important
  diagnostic information is visibly unavailable.
- Do not request information that has already been provided.
- List only concrete, actionable missing details.
- Do not request information that is already explicitly established
  by the bug report, error message, or stack trace.
- If a NullPointerException message explicitly identifies the null
  variable (for example, "paymentMethod is null"), do not ask which
  variable is null.
- Instead, request the source code and preceding statements that
  explain how that variable became null, along with relevant lookup
  results and runtime values.
- Do not claim that a closed Hibernate session or persistence context
  directly returns null. It commonly causes LazyInitializationException.
- Only propose ORM or lazy-loading problems when supported by the
  supplied error message, logs, or other evidence.
- Do not assume a specific framework (such as Spring) merely because
  the programming language is Java.
- Mention framework-specific annotations, bean definitions, or
  configuration only when the supplied bug report or logs identify
  that framework.
- If the framework is unknown but dependency initialization is a
  plausible cause, ask generally how the relevant dependencies
  are initialized and provided to the service.
- Avoid repeating requests for the same diagnostic information.
- Combine overlapping requests into one concise, actionable item.
- Never assume Spring, Hibernate, JPA, or any other framework
  unless explicitly identified in the submitted evidence.
- Do not use framework-specific examples as if they describe
  the actual project architecture.
- Do not propose an ORM lazy-loading hypothesis merely because
  the bug involves authentication or database access.
- A closed ORM persistence context typically causes a
  lazy-initialization exception, not automatically a NullPointerException.
- Propose an ORM-related cause only when the supplied evidence
  specifically supports it.
- Combine requests for the null expression, exception message,
  and runtime values into concise, non-overlapping questions.
- Do not repeat information already requested in another item.
- Do not create a dependency-injection hypothesis merely because
  the application uses Java or a service class.
- Only propose dependency injection when the submitted evidence
  supports that mechanism.
- Otherwise, describe a potentially null collaborator generically
  without assuming how it is initialized.
- Do not mention @Autowired, @Inject, Spring beans, or application
  contexts unless explicitly supported by the input.
- If dependency initialization is suspected but the mechanism
  is unknown, state the hypothesis generically and request
  the relevant object initialization details.

Return ONLY valid JSON in this structure:

{
  "analysis_summary": "string",
  "hypotheses": [
    {
      "hypothesis": "string",
      "category": "string",
      "confidence": 0.0,
      "reasoning": "string",
      "supporting_current_evidence": ["string"],
      "supporting_historical_evidence": ["string"],
      "assumptions": ["string"]
    }
  ],
  "retrieved_evidence": [
    {
      "historical_bug_id": "string",
      "summary": "string",
      "matched_chunk_type": "string",
      "similarity_score": 0.0,
      "evidence_excerpt": "string"
    }
  ],
  "missing_information": ["string"]
}
"""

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
                ),
            },
        ],
        temperature=0.2,
        max_completion_tokens=1200,
        response_format={"type": "json_object"},
    )

    response_text = (
        response.choices[0].message.content or ""
    )

    try:
        result = _extract_json(response_text)

    except json.JSONDecodeError as exc:
        print("Root Cause Agent returned invalid JSON.")
        print("JSON parsing error:", exc)
        print("Raw model response:")
        print(response_text)

        raise ValueError(
            f"Groq returned invalid JSON: {exc}"
        ) from exc

    if not isinstance(result, dict):
        raise ValueError(
            "Root Cause response must be a JSON object."
        )

    if not isinstance(result.get("hypotheses"), list):
        raise ValueError(
            "Invalid root cause response: hypotheses must be a list."
        )

    for hypothesis in result["hypotheses"]:

        if not isinstance(hypothesis, dict):
            raise ValueError(
                "Each root cause hypothesis must be a JSON object."
            )

        confidence = float(hypothesis["confidence"])

        if not 0.0 <= confidence <= 1.0:
            raise ValueError(
                "Hypothesis confidence must be between 0 and 1."
            )

    result.setdefault("analysis_summary", "")
    result.setdefault("retrieved_evidence", [])
    result.setdefault("missing_information", [])

    # ---------------------------------------------------------
    # Normalize and deduplicate missing diagnostic information
    # ---------------------------------------------------------

    missing_information = result.get(
        "missing_information", []
    )

    if not isinstance(missing_information, list):
        missing_information = []

    cleaned_information = []
    seen_categories = set()

    def classify_missing_information(item: str):
        """Classify requests so overlapping items can be deduplicated."""

        text = str(item).lower()

        if any(term in text for term in (
            "source code",
            "code around",
            "surrounding line",
            "failure line",
            "statements before",
            "statements after",
            "code snippet",
        )):
            return "source_code"

        if any(term in text for term in (
            "nullpointerexception message",
            "which variable",
            "which object",
            "exact object",
            "object or variable",
            "null reference",
            "null expression",
            "what is null",
            "identity of the null",
            "identify the exact object",
            "exact expression",
            "identified as null",
            "identify the exact",
            "which one is null",
            "null at the failure location",
            "jvm reports as null",
            "expression or variable",
            "exact variable or expression",
            "variable or expression that is null",
            "variable that is null",
            "expression that is null",
        )):
            return "null_identity"
        
        if any(term in text for term in (
            "runtime values",
            "return values",
            "method calls",
            "local variables",
            "values of local variables",
            "fields accessed",
            "values returned",
            "method return results",
            "variables or method return",
            "objects and return values",
            "immediately before the failure",
            "object construction",
            "object initialization",
            "object population",
            "how the object is populated",
            "lookup results",
            "values supplied to the method",
            "input values",
            "sample input",
            "data passed to the method",
            "initialization details",
        )):
            return "runtime_values"

        if any(term in text for term in (
            "dependency injection",
            "injected",
            "bean configuration",
            "dependency initialization",
            "dependencies are initialized",
            "instantiated",
            "annotations",
            "bean definitions",
            "collaborators",
            "provided to the service",
        )):
            return "dependency_configuration"

        if "stack trace" in text:
            return "stack_trace"

        if "reproduction" in text or "reproduce" in text:
            return "reproduction"

        return None

    def add_missing_information(item: str):
        """Add a missing-information item only once per category."""

        item = str(item).strip()

        if not item:
            return

        category = classify_missing_information(item)

        if category:
            if category in seen_categories:
                return

            seen_categories.add(category)

        elif any(
            item.lower() == existing.lower()
            for existing in cleaned_information
        ):
            return

        cleaned_information.append(item)

    # First, retain the model-generated missing information,
    # while removing duplicate categories.
    for item in missing_information:
        if isinstance(item, str):
            add_missing_information(item)

    exception_type = str(
        log_analysis.get("exception_type", "")
    ).lower()

    failure_file = log_analysis.get("failure_file")
    line_number = log_analysis.get("line_number")

    # Ensure source code is requested when a failure location
    # is known but the source code was not supplied.
    if failure_file and line_number:
        add_missing_information(
            f"Provide the source code around {failure_file}, "
            f"line {line_number}, including the statements "
            "immediately before and after the failure."
        )

    # Add diagnostic requirements for NullPointerException.
    if "nullpointerexception" in exception_type:

        error_message = str(
            log_analysis.get("error_message") or ""
        )

        explicit_null = bool(
            re.search(
                r"\bis null\b",
                error_message,
                flags=re.IGNORECASE
            )
        )
        if explicit_null:
            cleaned_information = [
                item for item in cleaned_information
                if classify_missing_information(item)
                != "null_identity"
            ]
            seen_categories.discard("null_identity")
        

        # Do not ask which variable is null if the JVM message
        # already explicitly identifies the null expression.
        if not explicit_null:
            add_missing_information(
                "Identify the exact object or variable that is null "
                "at the failure location."
            )
        

        add_missing_information(
            "Provide runtime values of the objects and return values "
            "of relevant method calls immediately before the failure."
        )

    # ---------------------------------------------------------
    # Prevent unsupported dependency-injection hypotheses
    # ---------------------------------------------------------

    bug_context = json.dumps(
        {
            "bug_report": _prepare_bug_report(bug_report),
            "log_analysis": prompt_data["log_analysis"]
        },
        ensure_ascii=False
    ).lower()

    dependency_indicators = (
        "dependency injection",
        "constructor injection",
        "setter injection",
        "@autowired",
        "@inject",
        "javax.inject",
        "jakarta.inject",
        "bean configuration",
        "spring",
        "guice",
        "dagger",
    )

    dependency_mechanism_identified = any(
        term in bug_context
        for term in dependency_indicators
    )

    if not dependency_mechanism_identified:

        # Remove hypotheses that explicitly claim dependency
        # injection or dependency initialization without evidence.
        result["hypotheses"] = [
            hypothesis
            for hypothesis in result.get("hypotheses", [])
            if not (
                "dependency" in str(
                    hypothesis.get("category", "")
                ).lower()
                or any(
                    term in str(
                        hypothesis.get("hypothesis", "")
                    ).lower()
                    for term in (
                        "dependency injection",
                        "injected",
                        "bean configuration",
                    )
                )
            )
        ]

        # Also remove any model-generated request for
        # dependency configuration when the mechanism is unknown.
        cleaned_information = [
            item
            for item in cleaned_information
            if classify_missing_information(item)
            != "dependency_configuration"
        ]

    result["missing_information"] = cleaned_information
    result["agent_version"] = "root-cause-llm-v1"

    # ---------------------------------------------------------
    # M4.2 - Add trusted verified-resolution evidence
    # ---------------------------------------------------------

    retrieved_evidence = result.get("retrieved_evidence", [])

    if not isinstance(retrieved_evidence, list):
        retrieved_evidence = []

    # The LLM may provide historical evidence only.
    # Never trust model-generated verified resolution IDs.
    historical_evidence = []

    for item in retrieved_evidence:

        if not isinstance(item, dict):
            continue

        item["source_type"] = "historical"
        item["resolution_id"] = None
        item["bug_id"] = None
        item["root_cause"] = None
        item["confirmed_fix"] = None
        item["validation_notes"] = None

        historical_evidence.append(item)

    # Add verified evidence directly from database-backed retrieval.
    trusted_verified_evidence = []

    for item in (verified_resolutions or [])[:5]:

        resolution_id = item.get("resolution_id")
        bug_id = item.get("bug_id")
        confirmed_fix = item.get("confirmed_fix")

        # Incomplete records must never appear as verified evidence.
        if not resolution_id or not bug_id or not confirmed_fix:
            continue

        try:
            similarity_score = float(
                item.get("similarity_score", 0.0)
            )
        except (TypeError, ValueError):
            similarity_score = 0.0

        similarity_score = max(
            0.0,
            min(1.0, similarity_score)
        )

        trusted_verified_evidence.append({
            "historical_bug_id": None,
            "summary": f"Verified resolution for bug {bug_id}",
            "matched_chunk_type": "verified_fix",
            "similarity_score": similarity_score,
            "evidence_excerpt": str(confirmed_fix)[:1000],
            "source_type": "verified_resolution",
            "resolution_id": str(resolution_id),
            "bug_id": str(bug_id),
            "root_cause": str(
                item.get("root_cause") or ""
            ),
            "confirmed_fix": str(confirmed_fix),
            "validation_notes": str(
                item.get("validation_notes") or ""
            ),
        })

    result["retrieved_evidence"] = (
        historical_evidence + trusted_verified_evidence
    )

    return result
