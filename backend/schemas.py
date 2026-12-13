from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
class AttachmentOut(BaseModel):
    original_name: str
    file_type: str
    file_size: int
    sha256: str
class TriageResultOut(BaseModel):
    bug_category: str
    severity: str
    priority: str
    affected_component: str
    confidence: float
    reasoning: str
    evidence: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    reported_severity: Optional[str] = None
    agent_version: str = "triage-rules-v1"

class LogAnalysisResultOut(BaseModel):
    exception_type: Optional[str] = None
    error_message: Optional[str] = None

    failure_file: Optional[str] = None
    failure_class: Optional[str] = None
    failure_method: Optional[str] = None
    line_number: Optional[int] = None

    probable_code_path: List[str] = Field(default_factory=list)

    confidence: float
    reasoning: str

    evidence: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)

    agent_version: str = "log-analysis-rules-v1"

class RootCauseEvidenceOut(BaseModel):
    historical_bug_id: Optional[str] = None
    summary: str = ""
    matched_chunk_type: str = ""
    similarity_score: float = 0.0
    evidence_excerpt: str = ""

    source_type: Literal[
        "historical",
        "verified_resolution"
    ] = "historical"

    resolution_id: Optional[str] = None
    bug_id: Optional[str] = None
    root_cause: Optional[str] = None
    confirmed_fix: Optional[str] = None
    validation_notes: Optional[str] = None


class RootCauseHypothesisOut(BaseModel):
    hypothesis: str
    category: str = "Unknown"
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    supporting_current_evidence: List[str] = Field(default_factory=list)
    supporting_historical_evidence: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)


class RootCauseResultOut(BaseModel):
    analysis_summary: str
    hypotheses: List[RootCauseHypothesisOut] = Field(default_factory=list)
    retrieved_evidence: List[RootCauseEvidenceOut] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    agent_version: str = "root-cause-llm-v1"


class DuplicateMatchOut(BaseModel):
    matching_bug_id: str

    match_type: Literal[
        "historical",
        "submitted",
        "verified_resolution"
    ]

    summary: str = ""
    project: str = ""
    component: str = ""

    exception_type: Optional[str] = None
    error_message: Optional[str] = None

    similarity_score: float = Field(ge=0.0, le=1.0)

    match_classification: Literal[
        "likely_duplicate",
        "related_issue"
    ]

    root_cause: Optional[str] = None
    resolution_summary: Optional[str] = None

    resolution_id: Optional[str] = None
    confirmed_fix: Optional[str] = None
    validation_notes: Optional[str] = None

    match_explanation: str = ""


class DuplicateDetectionResultOut(BaseModel):
    duplicate_status: Literal[
        "likely_duplicate",
        "related_issue",
        "new_unmatched"
    ] = "new_unmatched"

    is_duplicate: bool = False

    matching_bug_ids: List[str] = Field(default_factory=list)
    matches: List[DuplicateMatchOut] = Field(default_factory=list)

    analysis_summary: str = ""
    agent_version: str = "duplicate-detection-v1"


class RemediationEvidenceOut(BaseModel):
    historical_bug_id: Optional[str] = None
    issue_url: Optional[str] = None
    summary: str = ""
    evidence_excerpt: str = ""
    resolution_excerpt: str = ""

    source_type: Literal[
        "historical",
        "verified_resolution"
    ] = "historical"

    resolution_id: Optional[str] = None
    bug_id: Optional[str] = None
    confirmed_fix: Optional[str] = None
    validation_notes: Optional[str] = None
    developer_name: Optional[str] = None


class RemediationRecommendationOut(BaseModel):
    recommendation_id: str
    title: str
    approach: str
    affected_component: Optional[str] = None
    affected_module: Optional[str] = None
    implementation_steps: List[str] = Field(default_factory=list)

    evidence_type: Literal[
        "historical_evidence",
        "verified_resolution",
        "best_practice",
        "agent_reasoning"
    ]

    historical_references: List[RemediationEvidenceOut] = Field(
        default_factory=list
    )

    verified_resolution_references: List[RemediationEvidenceOut] = Field(
        default_factory=list
    )

    validation_steps: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    limitations: List[str] = Field(default_factory=list)


class RemediationResultOut(BaseModel):
    analysis_summary: str

    recommendations: List[RemediationRecommendationOut] = Field(
        default_factory=list
    )

    retrieved_evidence: List[RemediationEvidenceOut] = Field(
        default_factory=list
    )

    retrieved_verified_resolutions: List[RemediationEvidenceOut] = Field(
        default_factory=list
    )

    missing_information: List[str] = Field(default_factory=list)
    agent_version: str = "remediation-llm-v1"


class SimilarBugOut(BaseModel):
    matched_chunk_text: str = ""
    historical_bug_id: str
    summary: str
    description: str
    project: str
    component: str
    severity: str
    status: str
    issue_url: str
    matched_chunk_type: str
    similarity_score: float

class BugReportOut(BaseModel):
    bug_id: str
    title: str
    project_name: str
    programming_language: str
    severity: str
    description: str
    stack_trace: str
    error_logs: str
    status: str
    created_at: str

    attachments: List[AttachmentOut] = Field(default_factory=list)

    triage: Optional[TriageResultOut] = None
    triage_status: str = "pending"
    triage_error: Optional[str] = None

    log_analysis: Optional[LogAnalysisResultOut] = None
    log_analysis_status: str = "pending"
    log_analysis_error: Optional[str] = None

    root_cause: Optional[RootCauseResultOut] = None
    root_cause_status: str = "pending"
    root_cause_error: Optional[str] = None

    duplicate_detection: Optional[DuplicateDetectionResultOut] = None
    duplicate_detection_status: str = "pending"
    duplicate_detection_error: Optional[str] = None

    remediation: Optional[RemediationResultOut] = None
    remediation_status: str = "pending"
    remediation_error: Optional[str] = None

    agent_context: Optional[Dict[str, Any]] = None
    orchestration_status: str = "pending"
    # M4.2 - Knowledge Base Retrieval
    similar_bugs: List[SimilarBugOut] = Field(default_factory=list)
    retrieval_status: str = "pending"

    verified_retrieval_status: str = "pending"
    retrieved_verified_resolutions: List[Dict[str, Any]] = Field(
        default_factory=list
    )


class BugSubmissionResponse(BugReportOut):
    pass
    # M4.2 - Knowledge Base Retrieval
    similar_bugs: List[SimilarBugOut] = Field(default_factory=list)
    retrieval_status: str = "pending"

    verified_retrieval_status: str = "pending"
    retrieved_verified_resolutions: List[Dict[str, Any]] = Field(
        default_factory=list
    )


class BugSubmissionResponse(BugReportOut):
    pass



# -----------------------------------------
# DUPLICATE DETECTION OUTPUT SCHEMAS
# -----------------------------------------






# ============================================================
# M4.2 - VERIFIED RESOLUTION SCHEMAS
# ============================================================

class ResolutionCreate(BaseModel):
    bug_id: str
    root_cause: str
    resolution: str
    confirmed_fix: str
    validation_notes: str
    developer_name: str
    developer_confirmed: bool


class ResolutionOut(BaseModel):
    resolution_id: str
    bug_id: str
    root_cause: str
    resolution: str
    confirmed_fix: str
    validation_notes: str
    developer_name: str
    developer_confirmed: bool

    approval_status: Literal[
        "pending", "approved", "rejected"
    ]

    created_at: str
    approved_at: Optional[str] = None
    approved_by: Optional[str] = None

    rejected_by: Optional[str] = None
    rejection_reason: Optional[str] = None
    rejected_at: Optional[str] = None

    index_status: Literal[
        "pending", "indexed", "failed"
    ]

class ResolutionApproval(BaseModel):
    approved_by: str


class ResolutionRejection(BaseModel):
    rejected_by: str
    rejection_reason: str


