
import React from "react";

const percent = value =>
  typeof value === "number" && Number.isFinite(value)
    ? `${Math.round(value * 100)}%`
    : "N/A";

const list = value => Array.isArray(value) ? value : [];

function Status({ value, data }) {
  const status = value || (data ? "completed" : "insufficient_evidence");
  const label = status === "completed"
    ? "Completed"
    : status === "failed"
      ? "Failed"
      : status === "pending"
        ? "Pending"
        : "Insufficient Evidence";

  return <span className={`report-status ${status}`}>{label}</span>;
}

function Confidence({ value }) {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    return <p className="report-muted">Confidence not available.</p>;
  }

  return (
    <div className="report-confidence">
      <div><span>Confidence</span><strong>{percent(value)}</strong></div>
      <div className="report-progress">
        <span style={{ width: `${Math.max(0, Math.min(100, value * 100))}%` }} />
      </div>
    </div>
  );
}

function Empty({ children = "Insufficient Evidence — no reliable findings are available." }) {
  return <div className="report-empty">{children}</div>;
}

function Items({ items }) {
  const values = list(items).filter(Boolean);
  return values.length ? (
    <ul className="report-list">
      {values.map((item, index) => <li key={index}>{item}</li>)}
    </ul>
  ) : <Empty />;
}

function Section({ number, title, status, data, children }) {
  return (
    <section className="report-section">
      <div className="report-section-heading">
        <div className="report-section-title">
          <span>{number}</span>
          <h3>{title}</h3>
        </div>
        <Status value={status} data={data} />
      </div>
      {children}
    </section>
  );
}

function EvidenceCard({ item, index }) {
  const id = item.historical_bug_id || item.matching_bug_id || "Unknown";
  const url = item.issue_url;

  return (
    <article className="report-evidence" key={`${id}-${index}`}>
      <div className="report-evidence-heading">
        <strong>{item.summary || `Historical defect ${id}`}</strong>
        <span className="report-tag">Retrieved evidence</span>
      </div>
      <p className="report-muted">Historical Bug ID: {id}</p>
      {item.matched_chunk_type && <p>Matched content: {item.matched_chunk_type}</p>}
      {typeof item.similarity_score === "number" && (
        <p>Similarity: <strong>{percent(item.similarity_score)}</strong></p>
      )}
      {item.evidence_excerpt && (
        <details>
          <summary>View evidence excerpt</summary>
          <pre>{item.evidence_excerpt}</pre>
        </details>
      )}
      {item.resolution_excerpt && (
        <details>
          <summary>View recorded resolution</summary>
          <pre>{item.resolution_excerpt}</pre>
        </details>
      )}
      {url ? (
        <a href={url} target="_blank" rel="noreferrer">Open original defect ↗</a>
      ) : <small className="report-muted">Original issue URL not provided by the API.</small>}
    </article>
  );
}

export default function DiagnosisReport({ result }) {
  if (!result) return null;

  // Prefer top-level API output, with persisted agent_context as fallback.
  const context = result.agent_context || {};
  const triage = result.triage || context.triage;
  const logs = result.log_analysis || context.log_analysis;
  const root = result.root_cause || context.root_cause;
  const duplicate = result.duplicate_detection || context.duplicate_detection;
  const remediation = result.remediation || context.remediation;

  const similarBugs = list(result.similar_bugs || context.similar_bugs);
  const rootEvidence = list(root?.retrieved_evidence);
  const duplicateMatches = list(duplicate?.matches);
  const remediationEvidence = list(remediation?.retrieved_evidence);
  const recommendations = list(remediation?.recommendations);

  const agentStates = [
    ["Triage Agent", result.triage_status, triage],
    ["Log Analysis Agent", result.log_analysis_status, logs],
    ["Root Cause Agent", result.root_cause_status, root],
    ["Duplicate Detection Agent", result.duplicate_detection_status, duplicate],
    ["Remediation Agent", result.remediation_status, remediation]
  ];

  return (
    <section className="structured-report" id="diagnosis-results">
      <header className="report-header">
        <div>
          <span className="report-kicker">MILESTONE 3 · COMPLETE ANALYSIS</span>
          <h2>Bug Diagnosis Report</h2>
          <p>Unified findings from the five-agent diagnosis pipeline.</p>
        </div>
        <Status value={result.orchestration_status} data={context} />
      </header>

      <div className="report-id">
        <span>BUG REPORT ID</span>
        <code>{result.bug_id || "Unavailable"}</code>
      </div>

      <div className="report-overview">
        <div><span>Overall status</span><strong>{result.orchestration_status || "Unknown"}</strong></div>
        <div><span>Reported severity</span><strong>{result.severity || "N/A"}</strong></div>
        <div><span>Project</span><strong>{result.project_name || "N/A"}</strong></div>
        <div><span>Language</span><strong>{result.programming_language || "N/A"}</strong></div>
      </div>

      <Section number="00" title="Original Bug Submission" data={result}>
        <div className="report-input-grid">
          <div><span>Title</span><strong>{result.title || "N/A"}</strong></div>
          <div><span>Project</span><strong>{result.project_name || "N/A"}</strong></div>
          <div><span>Programming language</span><strong>{result.programming_language || "N/A"}</strong></div>
          <div><span>Reported severity</span><strong>{result.severity || "N/A"}</strong></div>
        </div>
        <div className="report-block">
          <b>Bug description</b>
          <p>{result.description || "No description supplied."}</p>
        </div>
        <div className="report-block">
          <b>Stack trace</b>
          <pre>{result.stack_trace || "No stack trace supplied."}</pre>
        </div>
        <div className="report-block">
          <b>Error logs</b>
          <pre>{result.error_logs || "No error logs supplied."}</pre>
        </div>
        <div className="report-block">
          <b>Attachments</b>
          {list(result.attachments).length ? (
            <ul className="report-list">
              {result.attachments.map((file, index) => (
                <li key={index}>
                  {file.original_name} · {file.file_type} · {file.file_size} bytes
                </li>
              ))}
            </ul>
          ) : <p className="report-muted">No attachments.</p>}
        </div>
      </Section>

      <Section number="01" title="Triage Agent" status={result.triage_status} data={triage}>
        {triage ? <>
          <div className="report-metrics">
            <div><span>Category</span><strong>{triage.bug_category || "N/A"}</strong></div>
            <div><span>Severity</span><strong>{triage.severity || "N/A"}</strong></div>
            <div><span>Priority</span><strong>{triage.priority || "N/A"}</strong></div>
            <div><span>Affected component</span><strong>{triage.affected_component || "N/A"}</strong></div>
          </div>
          <Confidence value={triage.confidence} />
          <div className="report-block"><b>Agent reasoning</b><p>{triage.reasoning || "No reasoning provided."}</p></div>
          <div className="report-block"><b>Supporting indicators</b><Items items={triage.evidence} /></div>
          <div className="report-block"><b>Missing information</b><Items items={triage.missing_information} /></div>
        </> : <Empty />}
        {result.triage_error && <p className="report-error">{result.triage_error}</p>}
      </Section>

      <Section number="02" title="Log Analysis Agent" status={result.log_analysis_status} data={logs}>
        {logs ? <>
          <div className="report-metrics">
            <div><span>Exception type</span><strong>{logs.exception_type || "Not detected"}</strong></div>
            <div><span>Failure file</span><strong>{logs.failure_file || "Not identified"}</strong></div>
            <div><span>Failure class</span><strong>{logs.failure_class || "Not identified"}</strong></div>
            <div><span>Failure method</span><strong>{logs.failure_method || "Not identified"}</strong></div>
            <div><span>Line number</span><strong>{logs.line_number ?? "N/A"}</strong></div>
          </div>
          <div className="report-block"><b>Error message</b><pre>{logs.error_message || "No error message detected."}</pre></div>
          <div className="report-block">
            <b>Probable code path</b>
            <Items items={logs.probable_code_path} />
          </div>
          <Confidence value={logs.confidence} />
          <div className="report-block"><b>Agent reasoning</b><p>{logs.reasoning || "No reasoning available."}</p></div>
          <div className="report-block"><b>Evidence</b><Items items={logs.evidence} /></div>
          <div className="report-block"><b>Missing information</b><Items items={logs.missing_information} /></div>
        </> : <Empty />}
        {result.log_analysis_error && <p className="report-error">{result.log_analysis_error}</p>}
      </Section>

      <Section number="03" title="Root Cause Agent" status={result.root_cause_status} data={root}>
        {root ? <>
          <div className="report-block"><b>Analysis summary</b><p>{root.analysis_summary || "No summary available."}</p></div>
          {list(root.hypotheses).length ? root.hypotheses.map((item, index) => (
            <article className="report-hypothesis" key={index}>
              <div className="report-evidence-heading">
                <strong>Hypothesis {index + 1}: {item.category || "Unclassified"}</strong>
                <span className="report-tag">Agent conclusion</span>
              </div>
              <p>{item.hypothesis}</p>
              <Confidence value={item.confidence} />
              <div className="report-block"><b>Reasoning</b><p>{item.reasoning}</p></div>
              <div className="report-block"><b>Supporting current evidence</b><Items items={item.supporting_current_evidence} /></div>
              <div className="report-block"><b>Supporting historical evidence</b><Items items={item.supporting_historical_evidence} /></div>
              <div className="report-block"><b>Assumptions</b><Items items={item.assumptions} /></div>
            </article>
          )) : <Empty>Insufficient Evidence — no root cause hypotheses were generated.</Empty>}
          <div className="report-block"><b>Retrieved historical defects</b>
            {rootEvidence.length ? rootEvidence.map((item, index) => <EvidenceCard item={item} index={index} key={index} />) : <Empty>No historical evidence was retrieved by this agent.</Empty>}
          </div>
          <div className="report-block"><b>Missing information</b><Items items={root.missing_information} /></div>
        </> : <Empty />}
        {result.root_cause_error && <p className="report-error">{result.root_cause_error}</p>}
      </Section>

      <Section number="04" title="Duplicate Detection Agent" status={result.duplicate_detection_status} data={duplicate}>
        {duplicate ? <>
          <div className="report-metrics">
            <div><span>Duplicate status</span><strong>{duplicate.duplicate_status || "Unknown"}</strong></div>
            <div><span>Confirmed duplicate?</span><strong>{duplicate.is_duplicate ? "Yes" : "No"}</strong></div>
            <div><span>Matching bug IDs</span><strong>{list(duplicate.matching_bug_ids).length}</strong></div>
          </div>
          <div className="report-block"><b>Agent analysis</b><p>{duplicate.analysis_summary || "No analysis summary available."}</p></div>
          <div className="report-block">
            <b>Matching defects</b>
            {duplicateMatches.length ? duplicateMatches.map((match, index) => {
              const similar = similarBugs.find(b => b.historical_bug_id === match.matching_bug_id);
              const url = similar?.issue_url;
              return (
                <article className="report-evidence" key={`${match.matching_bug_id}-${index}`}>
                  <div className="report-evidence-heading">
                    <strong>{match.summary || `Bug ${match.matching_bug_id}`}</strong>
                    <span className="report-tag">{match.match_classification || "Match"}</span>
                  </div>
                  <p>Bug ID: {match.matching_bug_id} · Type: {match.match_type}</p>
                  <p>Project: {match.project || "N/A"} · Component: {match.component || "N/A"}</p>
                  <Confidence value={match.similarity_score} />
                  <p>{match.match_explanation || "No match explanation available."}</p>
                  {match.root_cause && <p><b>Root cause:</b> {match.root_cause}</p>}
                  {match.resolution_summary && <p><b>Resolution summary:</b> {match.resolution_summary}</p>}
                  {url && <a href={url} target="_blank" rel="noreferrer">Open original defect ↗</a>}
                </article>
              );
            }) : <Empty>No matching defects were identified.</Empty>}
          </div>
        </> : <Empty />}
        {result.duplicate_detection_error && <p className="report-error">{result.duplicate_detection_error}</p>}
      </Section>

      <Section number="05" title="Remediation Agent" status={result.remediation_status} data={remediation}>
        {remediation ? <>
          <div className="report-block"><b>Remediation analysis</b><p>{remediation.analysis_summary || "No remediation summary available."}</p></div>
          {recommendations.length ? recommendations.map((rec, index) => (
            <article className="report-recommendation" key={rec.recommendation_id || index}>
              <div className="report-evidence-heading">
                <strong>{rec.recommendation_id}: {rec.title}</strong>
                <span className={`report-tag ${rec.evidence_type}`}>{(rec.evidence_type || "unknown").replaceAll("_", " ")}</span>
              </div>
              <p>{rec.approach}</p>
              <p className="report-muted">Component: {rec.affected_component || "N/A"} · Module: {rec.affected_module || "N/A"}</p>
              <Confidence value={rec.confidence} />
              <div className="report-block"><b>Implementation guidance</b><Items items={rec.implementation_steps} /></div>
              <div className="report-block"><b>Validation steps</b><Items items={rec.validation_steps} /></div>
              <div className="report-block"><b>Historical references supporting this recommendation</b>
                {list(rec.historical_references).length
                  ? rec.historical_references.map((item, i) => <EvidenceCard item={item} index={i} key={i} />)
                  : <Empty>No verified historical resolutions support this recommendation.</Empty>}
              </div>
              <div className="report-block"><b>Limitations</b><Items items={rec.limitations} /></div>
            </article>
          )) : <Empty>No remediation recommendations were generated.</Empty>}
          <div className="report-block"><b>Additional retrieved evidence</b>
            {remediationEvidence.length
              ? remediationEvidence.map((item, index) => <EvidenceCard item={item} index={index} key={index} />)
              : <Empty>No additional evidence was retrieved.</Empty>}
          </div>
          <div className="report-block"><b>Missing information</b><Items items={remediation.missing_information} /></div>
        </> : <Empty />}
        {result.remediation_error && <p className="report-error">{result.remediation_error}</p>}
      </Section>

      <Section number="06" title="Agent Execution Summary" data={context}>
        <div className="report-agent-list">
          {agentStates.map(([name, status, data]) => (
            <div key={name}>
              <span>{name}</span>
              <Status value={status} data={data} />
            </div>
          ))}
          <div><span>Historical retrieval</span><Status value={result.retrieval_status} data={similarBugs.length > 0} /></div>
          <div><span>Overall orchestration</span><Status value={result.orchestration_status} data={context} /></div>
        </div>
        <p className="report-disclaimer">
          Agent conclusions are automated assessments, not verified source-code changes.
          Retrieved historical records are evidence, not proof that their fixes apply to this bug.
          Recommendations must be reviewed and tested by a developer.
        </p>
      </Section>
    </section>
  );
}
