

\# 3. Agent Responsibilities, Inputs, Outputs, Prompts, Reasoning Flow, and Structured Schemas



\## 3.1 Introduction



The Intelligent Bug Diagnosis Platform uses five specialized agents to analyze submitted software defects. Each agent performs a specific task and passes its results to the orchestration layer or subsequent agents.



The agents use a combination of rule-based processing, semantic similarity, and Large Language Models (LLMs).



The five agents are:



1\. Triage Agent

2\. Log Analysis Agent

3\. Root Cause Agent

4\. Duplicate Detection Agent

5\. Remediation Agent



\## 3.2 Triage Agent



\*\*Implementation:\*\* `backend/agents/triage\_agent.py`



\*\*Agent version:\*\* `triage-rules-v1`



\### Responsibilities



The Triage Agent performs the initial classification of a submitted bug. It identifies the defect category, severity, priority, and potentially affected software component.



\### Inputs



\- Bug title

\- Bug description

\- Project name

\- Programming language

\- Reported severity



\### Processing and Reasoning Flow



1\. Reads the submitted bug information.

2\. Examines keywords and patterns using predefined rules.

3\. Identifies the probable bug category.

4\. Determines the affected component.

5\. Evaluates the available severity information.

6\. Assigns a priority level.

7\. Calculates a confidence score based on available evidence and missing information.



The agent is rule-based and does not use an LLM prompt.



\### Outputs



\- Bug category

\- Severity

\- Priority

\- Affected component

\- Confidence score

\- Reasoning

\- Evidence

\- Missing information

\- Reported severity



\### Structured Schema



| Field | Description |

|---|---|

| `bug\_category` | Identified defect category |

| `severity` | Critical, High, Medium, or Low |

| `priority` | P0, P1, P2, or P3 |

| `affected\_component` | Probable affected software component |

| `confidence` | Confidence score |

| `reasoning` | Explanation of classification |

| `evidence` | Supporting observations |

| `missing\_information` | Information required for better analysis |

| `reported\_severity` | Severity provided by the user |

| `agent\_version` | Agent implementation version |



The agent uses categories such as Security, Performance, UI, Compatibility, and Functional. It can identify components such as Authentication, Database, Frontend/UI, API/Backend, and Networking.



\## 3.3 Log Analysis Agent



\*\*Implementation:\*\* `backend/agents/log\_analysis\_agent.py`



\*\*Agent version:\*\* `log-analysis-rules-v1`



\### Responsibilities



The Log Analysis Agent examines stack traces and error logs to extract technical information about the failure.



It helps identify the exception type, error message, failure location, and probable code path.



\### Inputs



\- Bug title

\- Bug description

\- Stack trace

\- Error logs



\### Processing and Reasoning Flow



1\. Reads the submitted stack trace and logs.

2\. Identifies programming-language-specific error patterns.

3\. Detects exception types and error messages.

4\. Extracts file names, class names, method names, and line numbers where available.

5\. Identifies a probable code path.

6\. Generates confidence and evidence information.



The implementation includes pattern-based parsing for Java, Python, JavaScript, .NET, and Go.



The first parsed stack frame is treated as a candidate failure location, not necessarily the confirmed root cause.



\### Outputs



\- Exception type

\- Error message

\- Failure file

\- Failure class

\- Failure method

\- Line number

\- Probable code path

\- Confidence

\- Reasoning

\- Evidence

\- Missing information



\### Structured Schema



| Field | Description |

|---|---|

| `exception\_type` | Detected exception or error type |

| `error\_message` | Extracted error message |

| `failure\_file` | File associated with the failure |

| `failure\_class` | Class name, if available |

| `failure\_method` | Method or function name |

| `line\_number` | Extracted source-code line number |

| `probable\_code\_path` | Probable location of the failure |

| `confidence` | Confidence score |

| `reasoning` | Explanation of extracted findings |

| `evidence` | Relevant log or stack-trace evidence |

| `missing\_information` | Missing diagnostic details |

| `agent\_version` | Agent implementation version |



This agent is rule-based and does not use an LLM prompt.



\## 3.4 Root Cause Agent



\*\*Implementation:\*\* `backend/agents/root\_cause\_agent.py`



\*\*Agent version:\*\* `root-cause-llm-v1`



\### Responsibilities



The Root Cause Agent investigates the possible underlying reason for the reported defect.



It combines the submitted bug information, outputs from the Triage and Log Analysis agents, and retrieved historical or verified resolution evidence.



\### Inputs



\- Submitted bug report

\- Triage Agent output

\- Log Analysis Agent output

\- Top three historical defect matches

\- Retrieved verified resolutions, when available



\### Prompt and Reasoning Flow



The agent uses the Groq API through the `AsyncGroq` client.



Its prompt instructs the model to:



\- Analyze the current bug using the supplied evidence.

\- Consider triage and log-analysis findings.

\- Use historical defects as supporting context, not as proof.

\- Distinguish verified resolution evidence from historical evidence.

\- Avoid inventing bug IDs, files, methods, line numbers, or fixes.

\- Identify missing information when evidence is insufficient.

\- Return a structured JSON response.



The model uses a low temperature setting of `0.2` and a maximum completion limit of 1200 tokens.



\### Processing Steps



1\. Receives the bug report and earlier agent findings.

2\. Reviews the extracted error information.

3\. Examines relevant historical defects.

4\. Considers verified resolutions, if retrieved.

5\. Generates possible root-cause explanations.

6\. Identifies supporting evidence and uncertainty.

7\. Validates and normalizes the structured response.



\### Outputs



The agent produces a structured root-cause analysis containing possible causes, explanations, supporting evidence, confidence, and missing information.



Verified evidence is kept distinguishable from historical context.



\*\*Note:\*\* The model's reasoning is an evidence-based diagnosis hypothesis, not a guaranteed identification of the actual defect cause.



\## 3.5 Duplicate Detection Agent



\*\*Implementation:\*\* `backend/agents/duplicate\_detection\_agent.py`



\*\*Agent version:\*\* `duplicate-detection-v1`



\### Responsibilities



The Duplicate Detection Agent identifies whether a newly submitted bug is similar to an existing defect.



It compares the submitted bug with historical defects, previously submitted bugs, and available verified resolution matches.



\### Inputs



\- Submitted bug report

\- Current bug ID

\- Requested number of matches (`top\_k`)

\- Historical defect matches

\- Verified resolution matches



\### Processing and Reasoning Flow



1\. Converts bug information into an embedding.

2\. Compares it with available defect representations.

3\. Calculates semantic similarity scores.

4\. Applies configured duplicate and related-issue thresholds.

5\. Identifies matching bug IDs.

6\. Produces a duplicate classification and summary.



The agent uses embedding-based similarity and does not require an LLM prompt.



\### Similarity Thresholds



| Similarity Score | Classification |

|---|---|

| 0.82 or higher | Likely duplicate |

| 0.62 to below 0.82 | Related issue |

| Below 0.62 | No duplicate or related classification |



These are configured classification thresholds, not proof that two defects have identical root causes.



\### Outputs



\- Duplicate status

\- Duplicate indicator

\- Matching bug IDs

\- Similarity matches

\- Analysis summary

\- Agent version



\### Structured Schema



| Field | Description |

|---|---|

| `duplicate\_status` | Duplicate classification |

| `is\_duplicate` | Boolean duplicate indicator |

| `matching\_bug\_ids` | IDs of matching defects |

| `matches` | Similarity match details |

| `analysis\_summary` | Summary of comparison |

| `agent\_version` | Agent implementation version |



\## 3.6 Remediation Agent



\*\*Implementation:\*\* `backend/agents/remediation\_agent.py`



\*\*Agent version:\*\* `remediation-llm-v2`



\### Responsibilities



The Remediation Agent generates possible solutions and recommended validation steps for the identified defect.



It uses the outputs of the earlier agents and relevant historical or verified evidence.



\### Inputs



\- Submitted bug report

\- Triage findings

\- Log Analysis findings

\- Root Cause analysis

\- Duplicate Detection results

\- Historical defect evidence

\- Verified resolution evidence



\### Prompt and Reasoning Flow



The agent uses the Groq API through the `AsyncGroq` client.



Its prompt instructs the model to:



\- Generate actionable remediation steps.

\- Use the available diagnostic evidence.

\- Consider relevant historical and verified fixes.

\- Suggest appropriate validation and regression tests.

\- Avoid inventing files, commits, line numbers, bug IDs, or fixes.

\- Distinguish verified evidence from general best practices.

\- Return structured JSON.



The model uses a temperature setting of `0.2` and a maximum completion limit of 2200 tokens.



\### Processing Steps



1\. Receives all previous agent findings.

2\. Reviews the probable root cause.

3\. Examines duplicate and historical defect information.

4\. Considers verified fixes, if available.

5\. Generates proposed remediation steps.

6\. Recommends validation and regression testing.

7\. Validates references against trusted retrieval records.

8\. Classifies the evidence supporting recommendations.



\### Evidence Categories



| Category | Meaning |

|---|---|

| `historical\_evidence` | Information from previously reported defects |

| `verified\_resolution` | Approved and developer-confirmed resolution |

| `best\_practice` | General software engineering recommendation |

| `agent\_reasoning` | Recommendation derived from agent analysis |



Unsupported model-generated references are downgraded to best-practice evidence rather than being presented as verified facts.



\## 3.7 Combined Agent Workflow



The orchestration layer coordinates the five agents in the following sequence:



```text

&#x20;            Submitted Bug

&#x20;                  |

&#x20;                  v

&#x20;             Triage Agent

&#x20;                  |

&#x20;                  v

&#x20;           Log Analysis Agent

&#x20;                  |

&#x20;                  v

&#x20;            Root Cause Agent

&#x20;                  |

&#x20;                  v

&#x20;        Duplicate Detection Agent

&#x20;                  |

&#x20;                  v

&#x20;            Remediation Agent

&#x20;                  |

&#x20;                  v

&#x20;         Combined Diagnosis Report

```



The Root Cause Agent receives triage findings, log analysis findings, and retrieved evidence. The Duplicate Detection Agent compares the defect with available records. The Remediation Agent uses the combined diagnostic context to generate recommendations.



The agents execute sequentially, with individual error handling managed by the orchestration layer.



\## 3.8 Structured Output and Validation



The agents return structured outputs that can be stored and consumed by subsequent processing stages.



The platform uses structured schemas and validation to maintain consistent field formats.



Important validation practices include:



\- Checking required output fields.

\- Normalizing agent responses.

\- Maintaining confidence values.

\- Recording evidence and missing information.

\- Tracking agent versions and execution statuses.

\- Validating model-generated references against retrieved records.



The final agent context is persisted by the backend and returned through the bug APIs for frontend presentation.



\## 3.9 Conclusion



The five agents divide the defect diagnosis process into specialized tasks. Triage and Log Analysis perform rule-based extraction and classification, Root Cause and Remediation use LLM-assisted analysis, and Duplicate Detection uses semantic similarity.



The orchestration layer connects these agents and passes their structured outputs between stages. This modular design improves separation of responsibilities, supports independent testing, and provides a structured foundation for generating software bug diagnosis reports.



