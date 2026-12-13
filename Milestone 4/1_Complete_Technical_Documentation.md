

\# 1. Complete Technical Documentation: Architecture, Implementation, Agent Workflow, RAG Pipeline, Knowledge Base, and Evaluation Methodology



\## 1.1 Introduction



\### 1.1.1 Project Overview



The \*\*Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance\*\* is an AI-assisted software debugging system developed as part of the Infosys Springboard Virtual Internship Program.



The platform is designed to simplify and improve the software debugging process by automating several activities involved in defect analysis, including:



\- Bug report submission and validation.

\- Historical defect retrieval.

\- Bug classification and prioritization.

\- Stack trace and error log analysis.

\- Root cause hypothesis generation.

\- Duplicate and related defect detection.

\- Fix recommendation generation.

\- Knowledge-base-assisted diagnosis.

\- Defect analytics and structured reporting.



Traditional debugging often requires developers to manually inspect bug reports, application logs, stack traces, source code, and previously reported defects. This process can be time-consuming, particularly when dealing with large software projects and recurring defects.



The proposed platform combines rule-based analysis, semantic retrieval, vector similarity search, and Large Language Models (LLMs) to provide a structured debugging assistance workflow.



The system does not replace developer judgment. Instead, it provides evidence-based diagnostic assistance and recommendations that developers can review and validate.



\### 1.1.2 Problem Statement



Software development projects frequently encounter defects such as runtime exceptions, application failures, incorrect functionality, performance problems, and integration errors.



Developers generally need to perform several manual activities:



1\. Read and understand the bug description.

2\. Examine error logs and stack traces.

3\. Identify the affected component.

4\. Search historical bug reports.

5\. Investigate possible root causes.

6\. Determine whether the issue has already been reported.

7\. Identify potential fixes.

8\. Test the proposed corrections.



These activities are often distributed across multiple tools and repositories.



The absence of an integrated defect-analysis workflow creates several challenges:



\- Repeated investigation of previously encountered defects.

\- Difficulty locating relevant historical bug reports.

\- Manual interpretation of large stack traces.

\- Inconsistent bug classification and prioritization.

\- Difficulty identifying recurring defect patterns.

\- Lack of structured evidence for proposed fixes.

\- Limited reuse of previously confirmed resolutions.



The platform addresses these challenges through an integrated, multi-agent architecture supported by Retrieval-Augmented Generation (RAG).



\### 1.1.3 Project Objectives



The major objectives are:



1\. Develop a centralized interface for submitting and managing bug reports.

2\. Automatically classify submitted bugs based on their descriptions and available information.

3\. Extract useful diagnostic information from stack traces and error logs.

4\. Retrieve semantically similar historical defects.

5\. Generate evidence-grounded root cause hypotheses.

6\. Identify duplicate and related bug reports.

7\. Generate actionable fix recommendations.

8\. Maintain a separate knowledge base of approved and developer-confirmed resolutions.

9\. Present diagnosis results through a structured frontend interface.

10\. Support defect pattern analysis and evaluation of system performance.



\---



\## 1.2 System Architecture



\### 1.2.1 Architectural Overview



The platform follows a modular client-server architecture combined with a sequential multi-agent processing pipeline.



The React frontend communicates with a FastAPI backend through REST APIs. The backend validates submitted bug reports, retrieves relevant historical information, invokes specialized agents, stores analysis results, and returns structured diagnostic information.



The architecture consists of the following major components:



1\. Bug Submission Module.

2\. Backend API and Validation Layer.

3\. Historical Defect Knowledge Base.

4\. Embedding Generation and Vector Store.

5\. Verified Resolution Knowledge Base.

6\. Multi-Agent Diagnosis System.

7\. Agent Orchestration Layer.

8\. Application Database.

9\. Structured Findings Display.

10\. Defect Analytics Module.



\### 1.2.2 High-Level Architecture Diagram



```text

&#x20;                  USER / DEVELOPER

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             |    React Frontend      |

&#x20;             |                        |

&#x20;             | Bug Submission Form    |

&#x20;             | Diagnosis Report       |

&#x20;             | Analytics Dashboard    |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         | REST API

&#x20;                         v

&#x20;             +------------------------+

&#x20;             |     FastAPI Backend    |

&#x20;             |                        |

&#x20;             | Request Validation     |

&#x20;             | File Validation        |

&#x20;             | Bug ID Generation      |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             |  Bug Submission Module |

&#x20;             |                        |

&#x20;             | Bug Report Persistence |

&#x20;             | Attachment Storage     |

&#x20;             +------------------------+

&#x20;                         |

&#x20;            +------------+-------------+

&#x20;            |                          |

&#x20;            v                          v

&#x20;+------------------------+  +--------------------------+

&#x20;| Historical Defect KB   |  | Verified Resolution KB   |

&#x20;|                        |  |                          |

&#x20;| Eclipse Dataset        |  | Approved Fixes           |

&#x20;| SQLite Records         |  | Confirmed Resolutions    |

&#x20;+------------------------+  +--------------------------+

&#x20;            |                          |

&#x20;            v                          v

&#x20;+------------------------+  +--------------------------+

&#x20;| Text Preprocessing     |  | Verified Fix Retrieval   |

&#x20;| Chunking               |  |                          |

&#x20;| Sentence Embeddings    |  | Sentence Embeddings      |

&#x20;| FAISS Index            |  | Separate FAISS Index     |

&#x20;+------------------------+  +--------------------------+

&#x20;            |                          |

&#x20;            +------------+-------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             | Multi-Agent Orchestrator|

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             |     Triage Agent        |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             |   Log Analysis Agent    |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             |  Root Cause Agent       |

&#x20;             |  Groq LLM               |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             | Duplicate Detection     |

&#x20;             | Agent                   |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             |   Remediation Agent     |

&#x20;             |   Groq LLM              |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             | Structured Findings     |

&#x20;             | Persistence             |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;             +------------------------+

&#x20;             | React Diagnosis Report  |

&#x20;             | Analytics Dashboard     |

&#x20;             +------------------------+

&#x20;                         |

&#x20;                         v

&#x20;                   USER REVIEW

```



\### 1.2.3 Frontend Architecture



The frontend is developed using React and Vite.



Its primary responsibilities are:



\- Collecting bug report information.

\- Providing an interface for attaching supporting files.

\- Communicating with backend APIs.

\- Displaying diagnostic results.

\- Presenting agent-generated findings.

\- Displaying defect analytics.



Important frontend modules include:



| File | Responsibility |

|---|---|

| `src/App.jsx` | Main application component and module integration |

| `src/api.js` | API communication between frontend and backend |

| `src/DiagnosisReport.jsx` | Structured diagnosis report display |

| `src/main.jsx` | React application entry point |

| `src/styles.css` | Application styling |

| `src/components/analytics/AnalyticsDashboard.jsx` | Defect analytics interface |



\### 1.2.4 Backend Architecture



The backend is developed using Python and FastAPI.



It manages:



\- API request processing.

\- Bug report validation.

\- File upload validation.

\- Database operations.

\- Historical retrieval.

\- Verified-resolution retrieval.

\- Multi-agent execution.

\- Agent result persistence.

\- Analytics endpoints.



Important backend modules include:



| File or Directory | Responsibility |

|---|---|

| `main.py` | FastAPI application entry point |

| `routes/bugs.py` | Bug submission, retrieval, and agent orchestration |

| `routes/resolutions.py` | Resolution management APIs |

| `routes/analytics.py` | Analytics APIs |

| `agents/triage\_agent.py` | Bug classification and prioritization |

| `agents/log\_analysis\_agent.py` | Stack trace and log analysis |

| `agents/root\_cause\_agent.py` | LLM-based root cause analysis |

| `agents/duplicate\_detection\_agent.py` | Duplicate and related defect detection |

| `agents/remediation\_agent.py` | Fix recommendation generation |

| `chunking.py` | Historical defect preprocessing and chunking |

| `generate\_embeddings.py` | Embedding generation and FAISS index construction |

| `retrieval.py` | Historical defect retrieval |

| `verified\_retrieval.py` | Approved resolution retrieval |

| `app\_database.py` | Application database operations |



\### 1.2.5 Data Storage Architecture



The platform uses SQLite for persistent application and historical defect data, and FAISS for vector similarity search.



Two knowledge retrieval sources are maintained separately:



\*\*Historical Defect Knowledge Base\*\*



Contains historical software defects imported from the Eclipse dataset.



It supports:



\- Searching historical bug descriptions.

\- Retrieving similar defect records.

\- Finding matching stack traces and comments.

\- Providing historical resolution information when available.



\*\*Verified Resolution Knowledge Base\*\*



Contains resolutions that have been approved and marked as developer-confirmed.



It supports:



\- Retrieving previously approved fixes.

\- Reusing confirmed resolution information.

\- Providing trusted resolution evidence to diagnosis and remediation agents.



The separation prevents an unapproved resolution from being treated as a verified fix.



\---



\## 1.3 Technology Stack and Implementation Environment



\### 1.3.1 Technology Stack



| Component | Technology | Purpose |

|---|---|---|

| Frontend | React | User interface |

| Frontend Development Server | Vite | Frontend development and build |

| Backend | Python | Application logic |

| API Framework | FastAPI | REST API implementation |

| Database | SQLite | Persistent bug and resolution data |

| Vector Database / Index | FAISS | Similarity-based retrieval |

| Embedding Framework | SentenceTransformers | Text embedding generation |

| Embedding Model | all-MiniLM-L6-v2 | Semantic text representation |

| LLM Provider | Groq API | Root cause and remediation generation |

| Data Processing | Python | Dataset preprocessing |

| Validation | Pydantic and custom validation | Structured input/output validation |



\### 1.3.2 Embedding Model



The platform uses:



`sentence-transformers/all-MiniLM-L6-v2`



This model converts textual bug information into dense numerical vectors.



The generated vectors have 384 dimensions.



The embeddings represent semantic information from bug descriptions, comments, and stack traces.



Similar bug reports are expected to have relatively high vector similarity when their textual and technical characteristics are related.



\### 1.3.3 Large Language Model Integration



The Root Cause and Remediation agents use the Groq API.



The model is configurable using the `GROQ\_MODEL` environment variable.



The inspected default model is:



`openai/gpt-oss-120b`



The LLM is used to generate structured diagnostic hypotheses and recommendations using the information supplied by the orchestrator.



API credentials are configured through environment variables and are not included in source-controlled documentation.



\---



\## 1.4 Bug Submission and Validation Implementation



\### 1.4.1 Bug Submission Process



The user submits a bug report through the React interface.



The backend accepts the following information:



| Field | Description |

|---|---|

| `title` | Short description of the defect |

| `project\_name` | Name of the affected project |

| `programming\_language` | Programming language used |

| `severity` | User-reported severity |

| `description` | Detailed explanation of the bug |

| `stack\_trace` | Stack trace associated with the failure |

| `error\_logs` | Application error logs |

| `files` | Optional supporting attachments |



The request is processed through the `POST /bugs` endpoint.



\### 1.4.2 Input Validation



The backend performs validation before processing a submitted bug.



The inspected implementation applies the following restrictions:



| Validation | Configured Limit |

|---|---|

| Title | Required, maximum 180 characters |

| Description | Required, maximum 20,000 characters |

| Severity | Low, Medium, High, Critical |

| Stack trace | Maximum 100,000 characters |

| Error logs | Maximum 100,000 characters |

| Number of attachments | Maximum 5 |

| Individual attachment size | Maximum 10 MB |

| Total attachment size | Maximum 25 MB |



Supported attachment extensions:



\- `.txt`

\- `.log`

\- `.json`

\- `.csv`

\- `.pdf`



Additional validation includes:



\- UTF-8 validation for text files.

\- JSON parsing validation.

\- PDF signature validation using the `%PDF-` signature.

\- File extension validation.

\- Attachment size validation.



\### 1.4.3 Bug ID Generation



Each submitted bug is assigned a unique identifier in the following format:



```text

BUG-XXXXXXXX

```



The identifier uses eight uppercase hexadecimal characters generated using UUID-based logic.



\### 1.4.4 Attachment Storage



Validated files are stored under the backend upload directory.



The implementation uses generated UUID-based filenames.



Attachment metadata, including file information and SHA-256 hash, is stored in the application database.



This allows the application to maintain attachment records independently of the original uploaded filenames.



\---



\## 1.5 Multi-Agent Diagnosis Architecture



\### 1.5.1 Overview



The platform uses five specialized agents.



Each agent performs a particular diagnostic task.



The agents are:



1\. Triage Agent.

2\. Log Analysis Agent.

3\. Root Cause Analysis Agent.

4\. Duplicate Detection Agent.

5\. Remediation Agent.



The agents are coordinated by the bug submission and orchestration logic implemented in:



`backend/routes/bugs.py`



The inspected implementation executes these agents sequentially.



\### 1.5.2 Triage Agent



\*\*Implementation:\*\* Rule-based  

\*\*File:\*\* `backend/agents/triage\_agent.py`  

\*\*Version:\*\* `triage-rules-v1`



\#### Responsibility



The Triage Agent performs the initial classification of the submitted bug.



It determines:



\- Bug category.

\- Severity.

\- Priority.

\- Affected component.

\- Confidence.

\- Supporting evidence.

\- Missing information.



\#### Inputs



The agent receives:



\- Bug title.

\- Bug description.

\- Project name.

\- Programming language.

\- Reported severity.



\#### Classification Categories



The implementation identifies the following categories:



| Category | Description |

|---|---|

| Security | Security-related defects |

| Performance | Performance degradation or efficiency problems |

| UI | User interface-related defects |

| Compatibility | Compatibility-related problems |

| Functional | Default category for other functional defects |



\#### Affected Components



The agent identifies components using keyword and regular-expression rules.



Supported component categories include:



\- Authentication.

\- Database.

\- File / Storage.

\- Build / Deployment.

\- Memory / Runtime.

\- Networking.

\- Frontend / UI.

\- API / Backend.



If no relevant component is detected, the component is marked as Unknown.



\#### Severity and Priority Mapping



| Severity | Priority |

|---|---|

| Critical | P0 |

| High | P1 |

| Medium | P2 |

| Low | P3 |



\#### Confidence Calculation



The agent uses a weighted rule-based confidence calculation.



Confidence increases when:



\- A valid title is available.

\- The description contains sufficient information.

\- A category indicator is detected.

\- An affected component is detected.

\- Severity indicators are identified.



Confidence is reduced when important information is missing.



The result is constrained to a defined range between 0.20 and 0.95.



\#### Output Schema



The `TriageOutput` structure includes:



\- `bug\_category`

\- `severity`

\- `priority`

\- `affected\_component`

\- `confidence`

\- `reasoning`

\- `evidence`

\- `missing\_information`

\- `reported\_severity`

\- `agent\_version`



\#### Implementation Technique



The Triage Agent uses deterministic keyword matching, regular expressions, and structured validation.



It does not call an LLM.



\---



\### 1.5.3 Log Analysis Agent



\*\*Implementation:\*\* Rule-based  

\*\*File:\*\* `backend/agents/log\_analysis\_agent.py`  

\*\*Version:\*\* `log-analysis-rules-v1`



\#### Responsibility



The Log Analysis Agent examines stack traces and error logs to identify useful failure information.



It attempts to extract:



\- Exception type.

\- Error message.

\- Failure file.

\- Failure class.

\- Failure method.

\- Line number.

\- Probable code path.



\#### Inputs



\- Bug title.

\- Bug description.

\- Stack trace.

\- Error logs.



\#### Supported Log Patterns



The implementation includes parsers for:



\- Java exceptions and stack frames.

\- Python tracebacks.

\- JavaScript stack traces.

\- .NET stack traces.

\- Go panic messages.

\- Generic error and fatal log messages.

\- `Caused by` exception patterns.



\#### Processing Workflow



1\. Combine the available diagnostic text.

2\. Detect exception type.

3\. Extract the associated error message.

4\. Parse recognizable stack frames.

5\. Extract file, class, method, and line information.

6\. Identify missing diagnostic information.

7\. Calculate a confidence score.

8\. Return structured analysis results.



The first parsed stack frame is treated as a candidate failure location. It is not automatically considered the confirmed root cause.



\#### Confidence Calculation



The implementation begins with a base confidence score and increases it when diagnostic information is detected.



Evidence includes:



\- Exception type.

\- Error message.

\- Failure file.

\- Method.

\- Line number.

\- Multiple stack frames.



The confidence score is capped at 0.95.



\#### Output Schema



The `LogAnalysisOutput` structure contains:



\- `exception\_type`

\- `error\_message`

\- `failure\_file`

\- `failure\_class`

\- `failure\_method`

\- `line\_number`

\- `probable\_code\_path`

\- `confidence`

\- `reasoning`

\- `evidence`

\- `missing\_information`

\- `agent\_version`



\#### Implementation Technique



The agent uses regular expressions, stack-frame parsing, and Pydantic-based structured output validation.



It does not call an LLM.



\---



\### 1.5.4 Root Cause Analysis Agent



\*\*Implementation:\*\* LLM-based  

\*\*File:\*\* `backend/agents/root\_cause\_agent.py`  

\*\*Version:\*\* `root-cause-llm-v1`



\#### Responsibility



The Root Cause Agent analyzes the submitted bug using diagnostic information and retrieved evidence.



It generates possible explanations for why the defect occurred.



\#### Inputs



The agent receives:



\- Submitted bug report.

\- Triage results.

\- Log Analysis results.

\- Similar historical defects.

\- Verified resolution records, when available.



\#### LLM Integration



The agent uses the Groq API with a configurable model.



The inspected default is:



`openai/gpt-oss-120b`



\#### Processing Workflow



1\. Prepare the submitted bug report.

2\. Limit and organize the input context.

3\. Include triage and log-analysis findings.

4\. Include the top historical defect matches.

5\. Include approved verified-resolution evidence.

6\. Construct an evidence-focused system prompt.

7\. Send the request to the Groq chat completion API.

8\. Request structured JSON output.

9\. Parse the returned JSON.

10\. Validate the structure and confidence.

11\. Normalize evidence and missing-information fields.

12\. Return structured root cause results.



\#### Evidence-Grounding Strategy



The system prompt instructs the LLM to distinguish between:



\- Evidence from the current bug report.

\- Evidence from historical defects.

\- Evidence from approved verified resolutions.



The model is instructed not to invent:



\- Bug identifiers.

\- Source files.

\- Method names.

\- Line numbers.

\- Confirmed fixes.

\- Verified resolution identifiers.



Historical similarity is treated as supporting evidence, not proof that two defects have the same root cause.



The implementation also normalizes model-generated evidence and preserves trusted verified-resolution records separately.



\#### Output



The output contains structured root-cause hypotheses, confidence, supporting evidence, and missing information.



The exact schema is defined in the agent implementation and should be used as the authoritative reference when describing individual response fields.



\#### LLM Configuration



| Parameter | Configuration |

|---|---|

| Provider | Groq |

| Model | `GROQ\_MODEL` environment setting |

| Inspected default | `openai/gpt-oss-120b` |

| Temperature | 0.2 |

| Maximum completion tokens | 1200 |

| Response format | JSON |



\---



\### 1.5.5 Duplicate Detection Agent



\*\*Implementation:\*\* Embedding-based  

\*\*File:\*\* `backend/agents/duplicate\_detection\_agent.py`  

\*\*Version:\*\* `duplicate-detection-v1`



\#### Responsibility



The Duplicate Detection Agent determines whether a submitted bug is similar to previously reported defects.



It searches multiple sources:



1\. Historical Eclipse defects.

2\. Previously submitted application bug reports.

3\. Verified-resolution records.



\#### Input



\- Submitted bug report.

\- Current bug ID.

\- Historical retrieval results.

\- Verified-resolution matches.



\#### Text Preparation



The agent prepares a combined text representation from:



\- Title.

\- Project name.

\- Programming language.

\- Description.

\- Stack trace.

\- Error logs.



\#### Similarity Calculation



The system uses the SentenceTransformer embedding model.



The generated vectors are normalized.



Similarity is calculated using the dot product of normalized embeddings, which corresponds to cosine similarity.



\#### Classification Thresholds



The implementation defines:



| Similarity | Classification |

|---|---|

| Greater than or equal to 0.82 | Likely duplicate |

| Greater than or equal to 0.62 and below 0.82 | Related issue |

| Below 0.62 | No duplicate/related classification |



These thresholds can be configured using:



\- `DUPLICATE\_THRESHOLD`

\- `RELATED\_THRESHOLD`



\#### Duplicate Detection Workflow



1\. Prepare the current bug text.

2\. Retrieve similar historical defects.

3\. Compare against previously submitted bug reports.

4\. Compare available verified-resolution matches.

5\. Exclude the current bug from matching.

6\. Calculate similarity scores.

7\. Apply duplicate classification thresholds.

8\. Generate match explanations.

9\. Combine results from the different sources.

10\. Sort by similarity.

11\. Return the top matching results.



\#### Output



The agent returns:



\- `duplicate\_status`

\- `is\_duplicate`

\- `matching\_bug\_ids`

\- `matches`

\- `analysis\_summary`

\- `agent\_version`



Individual match information can include:



\- Matching bug ID.

\- Match type.

\- Summary.

\- Project.

\- Component.

\- Exception type.

\- Error message.

\- Similarity score.

\- Match classification.

\- Root cause.

\- Resolution summary.

\- Match explanation.



Verified-resolution matches can also contain resolution identifiers and confirmed-fix information.



\#### Implementation Technique



The agent uses semantic embeddings and configurable similarity thresholds.



It does not call an LLM.



\---



\### 1.5.6 Remediation Agent



\*\*Implementation:\*\* LLM-based  

\*\*File:\*\* `backend/agents/remediation\_agent.py`  

\*\*Version:\*\* `remediation-llm-v2`



\#### Responsibility



The Remediation Agent generates possible corrective actions for the submitted defect.



Its objective is to help developers understand how the defect could be addressed and how the proposed correction should be validated.



\#### Inputs



The agent receives:



\- Submitted bug report.

\- Triage output.

\- Log Analysis output.

\- Root Cause analysis.

\- Duplicate Detection results.

\- Historical defect evidence.

\- Verified resolution evidence.



\#### Processing Workflow



1\. Prepare the bug report and diagnostic information.

2\. Include previous agent outputs.

3\. Organize historical evidence.

4\. Identify available historical resolutions.

5\. Identify approved verified resolutions.

6\. Construct the remediation prompt.

7\. Call the Groq API.

8\. Request structured JSON recommendations.

9\. Parse and validate the response.

10\. Verify references against trusted evidence.

11\. Normalize unsupported evidence categories.

12\. Return structured remediation recommendations.



\#### Recommendation Requirements



The agent is instructed to generate:



\- Actionable correction steps.

\- Explanation of proposed changes.

\- Validation steps.

\- Regression-testing suggestions.

\- Supporting evidence categories.



\#### Evidence Categories



The implementation distinguishes:



\- `historical\_evidence`

\- `verified\_resolution`

\- `best\_practice`

\- `agent\_reasoning`



If a model-generated reference cannot be validated against the trusted retrieved records, the implementation downgrades the evidence category to best-practice guidance.



\#### Prompt Safeguards



The prompt instructs the model not to invent:



\- Source files.

\- Commits.

\- Line numbers.

\- Bug identifiers.

\- Confirmed fixes.



The agent also identifies when historical or verified evidence is unavailable.



\#### LLM Configuration



| Parameter | Configuration |

|---|---|

| Provider | Groq |

| Model | `GROQ\_MODEL` environment setting |

| Inspected default | `openai/gpt-oss-120b` |

| Temperature | 0.2 |

| Maximum completion tokens | 2200 |

| Response format | JSON |



\---



\## 1.6 Agent Orchestration and Workflow



\### 1.6.1 Orchestration Architecture



The orchestration logic is implemented in:



`backend/routes/bugs.py`



The orchestrator coordinates retrieval and the five specialized agents.



It also manages:



\- Input preparation.

\- Agent execution.

\- Exception handling.

\- Result persistence.

\- Overall execution status.

\- API response construction.



\### 1.6.2 Complete Agent Workflow



The workflow begins when the user submits a bug report.



\*\*Step 1: Bug Submission\*\*



The frontend sends the report to the backend through the `POST /bugs` endpoint.



\*\*Step 2: Validation and Persistence\*\*



The backend validates required fields and uploaded attachments.



A unique bug ID is generated and the submitted report is stored in SQLite.



\*\*Step 3: Historical Retrieval\*\*



The backend constructs a query using the bug title, project name, programming language, description, stack trace, and error logs.



The historical retrieval module searches the FAISS index and returns similar historical defects.



\*\*Step 4: Verified Resolution Retrieval\*\*



The backend searches the separate verified-resolution index.



Only approved and developer-confirmed records are eligible.



If no eligible records exist, the retrieval result may be empty.



\*\*Step 5: Triage Analysis\*\*



The Triage Agent determines the defect category, severity, priority, and affected component.



\*\*Step 6: Log Analysis\*\*



The Log Analysis Agent extracts exception information and probable failure locations.



\*\*Step 7: Root Cause Analysis\*\*



The Root Cause Agent receives the submitted bug, triage results, log analysis, historical matches, and verified resolutions.



It generates evidence-grounded root-cause hypotheses.



\*\*Step 8: Duplicate Detection\*\*



The Duplicate Detection Agent compares the current bug with historical defects, previously submitted reports, and verified-resolution matches.



\*\*Step 9: Remediation Generation\*\*



The Remediation Agent receives the previous diagnostic outputs and available evidence.



It generates possible corrective actions and validation guidance.



\*\*Step 10: Persistence\*\*



The backend stores the agent context, status, errors, and analysis timestamp.



Triage results are also persisted separately.



\*\*Step 11: Response Generation\*\*



The backend returns the bug ID, agent outputs, retrieval information, agent statuses, and overall orchestration status.



\*\*Step 12: Frontend Display\*\*



The React frontend displays the structured diagnosis report.



\### 1.6.3 Workflow Diagram



```text

&#x20;            Submit Bug Report

&#x20;                    |

&#x20;                    v

&#x20;           Validate Bug and Files

&#x20;                    |

&#x20;                    v

&#x20;             Save in SQLite

&#x20;                    |

&#x20;                    v

&#x20;         Retrieve Historical Bugs

&#x20;                    |

&#x20;                    v

&#x20;       Retrieve Verified Resolutions

&#x20;                    |

&#x20;                    v

&#x20;               Triage Agent

&#x20;                    |

&#x20;                    v

&#x20;            Log Analysis Agent

&#x20;                    |

&#x20;                    v

&#x20;             Root Cause Agent

&#x20;                    |

&#x20;                    v

&#x20;          Duplicate Detection Agent

&#x20;                    |

&#x20;                    v

&#x20;             Remediation Agent

&#x20;                    |

&#x20;                    v

&#x20;          Store Agent Context

&#x20;                    |

&#x20;                    v

&#x20;          Construct API Response

&#x20;                    |

&#x20;                    v

&#x20;         Structured Diagnosis Report

&#x20;                    |

&#x20;                    v

&#x20;               User Review

```



\### 1.6.4 Sequential Execution



The inspected implementation executes the five agents sequentially.



This means that later agents can consume the outputs of earlier agents.



For example:



\- Root Cause receives Triage and Log Analysis results.

\- Remediation receives Root Cause and Duplicate Detection results.



The implementation does not execute all agents in parallel.



\### 1.6.5 Failure Handling



Each agent execution is protected by individual exception handling.



If an agent fails, its error and status are recorded.



The orchestration logic still attempts the remaining agents.



The overall status is determined as follows:



| Condition | Orchestration Status |

|---|---|

| All five agents complete | `completed` |

| All five agents fail | `failed` |

| Some succeed and some fail | `partial` |



This design helps preserve partial diagnostic results when one stage encounters an error.



\---



\## 1.7 Retrieval-Augmented Generation (RAG) Pipeline



\### 1.7.1 Introduction



Retrieval-Augmented Generation is a technique that combines information retrieval with generative language models.



Instead of relying entirely on information stored in the language model, the system retrieves relevant external records and supplies them as context.



In this platform, historical software defects are retrieved using semantic vector search.



The retrieved information is then supplied to the Root Cause and Remediation agents.



This helps the agents produce recommendations grounded in available project-related evidence.



\### 1.7.2 RAG Architecture



The historical RAG pipeline consists of:



1\. Historical dataset ingestion.

2\. Data preprocessing.

3\. Text extraction.

4\. Text chunking.

5\. Embedding generation.

6\. FAISS vector indexing.

7\. Query embedding generation.

8\. Similarity search.

9\. Candidate filtering and ranking.

10\. Context construction.

11\. LLM-based diagnosis and recommendation generation.



\### 1.7.3 Historical Dataset Ingestion



The historical defect dataset is:



`backend/data/raw/eclipse/sample\_data.csv`



The historical records are stored in:



`backend/data/processed/historical\_bugs.db`



The inspected dataset contains 100 historical bug records.



The historical database provides defect information for retrieval and diagnosis.



\### 1.7.4 Data Preprocessing



The chunking implementation processes historical defect records.



It uses information from fields such as:



\- Summary.

\- Description.

\- Comments.

\- Resolution-related fields.



The preprocessing logic performs several operations.



\*\*Description extraction\*\*



The summary and description are combined to create descriptive content.



\*\*Comment extraction\*\*



Comments are parsed from JSON where possible.



The implementation also attempts to repair double-escaped quotation marks.



If parsing fails, the raw text is used as a fallback.



Text values are recursively extracted from comment structures and deduplicated.



\*\*Stack trace extraction\*\*



Regular-expression patterns identify technical traces, including:



\- Exception messages.

\- Error messages.

\- `Caused by` statements.

\- Java stack frames.

\- Python traceback information.

\- Additional stack-frame indicators.



\### 1.7.5 Text Chunking



Large historical defect descriptions and comments are divided into smaller chunks.



The inspected configuration is:



| Parameter | Value |

|---|---:|

| Chunk size | 1800 characters |

| Chunk overlap | 250 characters |



Chunk overlap helps preserve contextual continuity when a large text section is divided into multiple pieces.



The implementation attempts to split text at word boundaries where possible.



Each chunk is assigned a unique identifier generated using SHA-256-based logic.



The chunk identifier is derived from:



\- Bug ID.

\- Chunk type.

\- Chunk index.

\- Chunk text.



\### 1.7.6 Historical Chunk Distribution



The inspected historical vector index contains 404 chunks.



| Chunk Type | Number of Chunks |

|---|---:|

| Description | 117 |

| Comments | 208 |

| Stack Trace | 79 |

| \*\*Total\*\* | \*\*404\*\* |



The chunk distribution demonstrates that the historical defect knowledge base contains different types of diagnostic information.



\### 1.7.7 Embedding Generation



The system uses the SentenceTransformer model:



`all-MiniLM-L6-v2`



The embedding generation implementation is located in:



`backend/generate\_embeddings.py`



The model converts each chunk into a dense numerical vector.



The inspected configuration includes:



| Parameter | Value |

|---|---|

| Model | all-MiniLM-L6-v2 |

| Batch size | 32 |

| Vector dimension | 384 |

| Data type | float32 |

| Normalization | Enabled |



The embeddings are normalized during generation.



Normalization is important because it enables efficient cosine-similarity calculation through inner-product search.



\### 1.7.8 FAISS Vector Indexing



FAISS is used to store and search the generated vectors.



The implementation uses:



`IndexFlatIP`



This is an exact inner-product similarity index.



Since the embeddings are normalized, inner-product similarity corresponds to cosine similarity.



The generated files are:



```text

backend/data/processed/

&#x20;   bug\_chunks.faiss

&#x20;   bug\_metadata.json

```



The metadata file stores information associated with each indexed chunk.



The inspected metadata fields include:



\- `chunk\_id`

\- `bug\_id`

\- `source`

\- `project`

\- `component`

\- `chunk\_type`

\- `chunk\_text`



The retrieval loader checks that the number of indexed vectors matches the number of metadata records.



This prevents mismatched vector and metadata entries from being used silently.



\### 1.7.9 Query Embedding Generation



When a new bug is submitted, the backend prepares a search query using:



\- Bug title.

\- Project name.

\- Programming language.

\- Description.

\- Stack trace.

\- Error logs.



The query is encoded using the same SentenceTransformer model.



The resulting vector is normalized before searching the FAISS index.



Using the same model for historical chunks and new queries ensures that both are represented in the same embedding space.



\### 1.7.10 Historical Similarity Retrieval



The historical retrieval function is:



```python

find\_similar\_bugs(query, top\_k=5, context=None)

```



The default number of returned results is five.



The retrieval process performs the following operations:



1\. Encode the submitted query.

2\. Normalize the query embedding.

3\. Search the FAISS index.

4\. Retrieve candidate chunks.

5\. Apply technical-token filtering.

6\. Apply additional filtering to comment chunks.

7\. Retrieve complete historical bug records from SQLite.

8\. Keep the best matching chunk for each historical bug.

9\. Apply ranking adjustments.

10\. Return the top-k historical defects.



The candidate search count is calculated using:



```python

search\_count = min(index.ntotal, max(50, top\_k \* 10))

```



\### 1.7.11 Semantic and Lexical Filtering



The retrieval implementation combines semantic similarity with technical-token overlap.



Technical tokens help identify important terms such as:



\- Exception names.

\- Class names.

\- Method names.

\- Error identifiers.

\- Technical keywords.



The implementation removes common stop words and certain non-informative project or language terms.



The inspected filtering conditions are:



\*\*General candidate filtering\*\*



A candidate is rejected when both conditions are true:



\- Raw similarity score is below 0.45.

\- Technical overlap count is below 2.



\*\*Comment candidate filtering\*\*



A comment chunk is rejected when both conditions are true:



\- Technical overlap count is below 3.

\- Raw similarity score is below 0.50.



\*\*Ranking adjustment\*\*



Description and stack-trace chunks receive a +0.02 adjustment.



The final ranking considers the adjusted score and technical overlap.



The implementation keeps the best matching chunk per historical bug before returning results.



\### 1.7.12 Retrieval Output



The retrieval module can return:



\- Historical bug ID.

\- Summary.

\- Description.

\- Project.

\- Component.

\- Severity.

\- Status.

\- Issue URL.

\- Matched chunk type.

\- Matched chunk text.

\- Similarity score.

\- Technical overlap.

\- Technical overlap count.

\- Adjusted score.

\- Historical resolution information.



The matched text is limited to a maximum of 1500 characters in the returned record.



\*\*Important implementation distinction:\*\* the adjusted score is used for ranking, while the returned `similarity\_score` is the raw FAISS score. Duplicate classification uses its own thresholds and should not be confused with historical retrieval filtering.



\### 1.7.13 Context Construction for LLM Agents



The retrieved historical defects are passed to the Root Cause Agent.



The agent receives:



\- Current bug details.

\- Triage results.

\- Log Analysis results.

\- Top historical matches.

\- Verified resolution information.



The Root Cause Agent prepares bounded context and sends it to the Groq API.



The Remediation Agent receives the earlier diagnostic results together with historical and verified evidence.



This architecture combines retrieval with LLM generation.



\### 1.7.14 RAG Pipeline Summary



```text

Historical Eclipse Dataset

&#x20;          |

&#x20;          v

&#x20;     SQLite Storage

&#x20;          |

&#x20;          v

&#x20;   Text Preprocessing

&#x20;          |

&#x20;          v

&#x20;     Text Chunking

&#x20;          |

&#x20;          v

&#x20;SentenceTransformer Model

&#x20;          |

&#x20;          v

&#x20;  384-Dimensional Vectors

&#x20;          |

&#x20;          v

&#x20;     FAISS IndexFlatIP

&#x20;          |

&#x20;          v

&#x20;      Vector Metadata

&#x20;          |

&#x20;          |

&#x20;          |                    New Bug Report

&#x20;          |                          |

&#x20;          |                          v

&#x20;          |                  Query Preparation

&#x20;          |                          |

&#x20;          |                          v

&#x20;          |                 Query Embedding

&#x20;          |                          |

&#x20;          +--------------------------+

&#x20;                         |

&#x20;                         v

&#x20;                 Similarity Search

&#x20;                         |

&#x20;                         v

&#x20;                Candidate Filtering

&#x20;                         |

&#x20;                         v

&#x20;                Historical Bug Records

&#x20;                         |

&#x20;                         v

&#x20;                 Context Construction

&#x20;                         |

&#x20;                         v

&#x20;                  Root Cause Agent

&#x20;                         |

&#x20;                         v

&#x20;                  Remediation Agent

&#x20;                         |

&#x20;                         v

&#x20;               Structured Recommendations

```



\---



\## 1.8 Knowledge Base Architecture



\### 1.8.1 Introduction



The platform maintains two distinct knowledge sources:



1\. Historical Defect Knowledge Base.

2\. Verified Resolution Knowledge Base.



The first provides historical defect information.



The second stores approved and developer-confirmed resolution information.



Maintaining separate sources allows the system to distinguish between previously reported defects and resolutions that have passed the application's approval and confirmation conditions.



\### 1.8.2 Historical Defect Knowledge Base



The historical knowledge base is populated using the Eclipse sample dataset.



The historical records are stored in:



`backend/data/processed/historical\_bugs.db`



The inspected historical dataset contains:



\- 100 bug records.

\- 404 generated text chunks.



The chunks are divided into:



\- Description chunks.

\- Comment chunks.

\- Stack-trace chunks.



The historical index is stored in FAISS.



The historical knowledge base is used to:



\- Find similar defects.

\- Identify recurring error patterns.

\- Retrieve historical descriptions.

\- Retrieve relevant comments.

\- Provide previous resolution information when available.



\### 1.8.3 Verified Resolution Knowledge Base



The verified-resolution knowledge base is maintained separately.



Its index files are:



```text

backend/data/processed/

&#x20;   verified\_fixes.faiss

&#x20;   verified\_fixes\_metadata.json

```



The implementation is located in:



`backend/verified\_retrieval.py`



The knowledge base is populated through the resolution management workflow.



A resolution becomes eligible for indexing only when:



\- Its approval status is `approved`.

\- It is marked as developer-confirmed.



\### 1.8.4 Verified Resolution Data



The inspected verified-resolution retrieval implementation uses information including:



\- Resolution ID.

\- Bug ID.

\- Root cause.

\- Resolution.

\- Confirmed fix.

\- Validation notes.

\- Developer name.

\- Approval information.

\- Approval timestamp.

\- Content hash.



The searchable text is constructed from the bug ID, root cause, resolution, confirmed fix, and validation notes.



\### 1.8.5 Verified Index Rebuilding



The function:



```python

rebuild\_verified\_index()

```



rebuilds the verified-resolution vector index.



Its workflow is:



1\. Retrieve eligible approved resolutions from the database.

2\. Construct searchable text.

3\. Generate embeddings using the shared SentenceTransformer model.

4\. Normalize embeddings.

5\. Create a FAISS `IndexFlatIP`.

6\. Save the vector index.

7\. Save corresponding metadata.

8\. Verify index and metadata counts.

9\. Update the database indexing status.

10\. Clear cached index data.



The implementation uses temporary files and atomic file replacement when updating the index and metadata.



\### 1.8.6 Verified Resolution Retrieval



The retrieval function is:



```python

find\_similar\_verified\_resolutions(

&#x20;   query,

&#x20;   top\_k=5,

&#x20;   exclude\_bug\_id=None

)

```



It:



1\. Loads the verified index and metadata.

2\. Encodes the new query.

3\. Searches for similar approved resolutions.

4\. Excludes the current bug when requested.

5\. Rechecks approval and developer-confirmation conditions against the database.

6\. Returns eligible matching resolution records.



The implementation does not define a fixed similarity cutoff for this verified-resolution retrieval function. It returns ranked eligible results.



\### 1.8.7 Knowledge Base Growth Workflow



The intended knowledge-base growth process is:



```text

Bug Submitted

&#x20;     |

&#x20;     v

Bug Diagnosis

&#x20;     |

&#x20;     v

Developer Investigates

&#x20;     |

&#x20;     v

Resolution Submitted

&#x20;     |

&#x20;     v

Developer Confirmation

&#x20;     |

&#x20;     v

Resolution Approval

&#x20;     |

&#x20;     v

Verified Resolution Database

&#x20;     |

&#x20;     v

Embedding Generation

&#x20;     |

&#x20;     v

Verified FAISS Index Rebuilt

&#x20;     |

&#x20;     v

Future Related Bug Submitted

&#x20;     |

&#x20;     v

Verified Resolution Retrieved

&#x20;     |

&#x20;     v

Root Cause / Remediation Context

```



This workflow enables the platform to reuse previously approved and developer-confirmed fixes.



\*\*Current implementation status:\*\* the resolution submission, approval, and indexing mechanisms have been identified. However, the inspected verified-resolution index currently contains zero approved fixes. A complete live demonstration of adding an approved fix and retrieving it for a subsequent bug is still required.



\---



\## 1.9 Semantic Similarity and Duplicate Detection



\### 1.9.1 Purpose



Semantic similarity is used to identify defects that describe similar technical problems even when their wording differs.



For example, two bug reports may describe the same type of failure using different sentences.



A keyword-only search may fail to identify such relationships.



Embedding-based similarity provides a mechanism for comparing their semantic representations.



\### 1.9.2 Similarity Calculation



The system generates normalized embeddings for bug reports.



Cosine similarity is calculated using:



\\\[

\\text{Cosine Similarity}(A,B)

=

\\frac{A \\cdot B}{\\|A\\|\\|B\\|}

\\]



Since the vectors are normalized:



\\\[

\\text{Cosine Similarity}(A,B)=A\\cdot B

\\]



The implementation uses FAISS inner-product search for this calculation.



\### 1.9.3 Duplicate Classification



The Duplicate Detection Agent uses the following thresholds:



| Similarity Score | Classification |

|---|---|

| ≥ 0.82 | Likely duplicate |

| ≥ 0.62 and < 0.82 | Related issue |

| < 0.62 | No duplicate/related classification |



The thresholds are configurable through environment variables.



These values represent application classification rules. They are not experimentally established guarantees of duplicate-detection accuracy.



\### 1.9.4 Historical Retrieval Versus Duplicate Classification



The system uses different logic for historical retrieval and duplicate detection.



Historical retrieval uses semantic and technical-token filtering.



Duplicate detection uses classification thresholds to identify likely duplicates and related issues.



These mechanisms serve different purposes and must be documented separately.



\---



\## 1.10 Application Database and Result Persistence



\### 1.10.1 Database Usage



SQLite is used for persistent application data.



The backend database layer is implemented through:



\- `backend/app\_database.py`

\- `backend/database.py`



The application stores submitted bug reports and associated analysis information.



\### 1.10.2 Bug Report Persistence



When a user submits a bug:



1\. The backend generates a bug ID.

2\. The bug report is stored.

3\. Attachment metadata is stored.

4\. The initial submission status is recorded.

5\. The agent orchestration process begins.



\### 1.10.3 Agent Result Persistence



The inspected orchestration implementation stores agent context in the application database.



Stored information includes:



\- Agent results.

\- Agent execution statuses.

\- Error information.

\- Analysis timestamp.



Triage results are also stored separately.



This supports later retrieval of the submitted bug and its analysis results.



\### 1.10.4 Resolution Persistence



The resolution workflow stores resolution information and approval-related fields.



The verified-resolution retrieval implementation checks the resolution's approval status and developer-confirmation state before returning it as verified evidence.



The complete table definitions and every field should be documented separately after final database schema inspection.



\---



\## 1.11 API Architecture



\### 1.11.1 REST API Implementation



The backend exposes REST endpoints using FastAPI.



The API handles bug submission, bug retrieval, resolution management, and analytics.



\### 1.11.2 Bug Management APIs



| HTTP Method | Endpoint | Purpose |

|---|---|---|

| POST | `/bugs` | Submit a bug, validate attachments, retrieve evidence, and run agents |

| GET | `/bugs` | Retrieve recent bug reports |

| GET | `/bugs/{bug\_id}` | Retrieve an individual bug and its stored analysis |



The list endpoint clamps its requested result limit between 1 and 100.



\### 1.11.3 API Documentation



FastAPI provides interactive API documentation during local backend execution.



The Swagger UI is available at:



```text

http://127.0.0.1:8000/docs

```



\### 1.11.4 Resolution and Analytics APIs



Additional route modules are present:



\- `backend/routes/resolutions.py`

\- `backend/routes/analytics.py`



These provide the resolution-management and analytics functionality.



Their exact endpoint paths and request/response schemas should be taken from the route implementations when preparing the dedicated API documentation section.



\---



\## 1.12 Defect Analytics



\### 1.12.1 Overview



The project contains a dedicated analytics module for analyzing defect information.



The identified backend files are:



\- `backend/analytics/analytics\_service.py`

\- `backend/analytics/clustering.py`

\- `backend/analytics/schemas.py`

\- `backend/routes/analytics.py`



The frontend analytics interface is:



`frontend/src/components/analytics/AnalyticsDashboard.jsx`



\### 1.12.2 Purpose



The analytics module is intended to help developers understand defect patterns and identify recurring issues.



Potential uses include:



\- Examining bug distributions.

\- Identifying frequently affected components.

\- Understanding defect categories.

\- Studying recurring technical failures.

\- Supporting software quality analysis.



The exact metrics, clustering calculations, and dashboard visualizations must be documented from the corresponding analytics implementation and actual API outputs.



\---



\## 1.13 Evaluation Methodology



\### 1.13.1 Evaluation Objectives



The platform is evaluated to examine:



1\. Functional correctness.

2\. API behavior.

3\. Agent execution.

4\. Structured output validation.

5\. Historical retrieval quality.

6\. Insufficient-evidence handling.

7\. End-to-end processing time.

8\. Knowledge-base indexing and retrieval behavior.



The evaluation combines automated tests, selected retrieval experiments, and end-to-end test submissions.



\### 1.13.2 Automated Testing



The project includes tests for:



\- Triage Agent.

\- Log Analysis Agent.

\- Duplicate Detection Agent.

\- Root Cause Agent.

\- Remediation Agent.

\- File validation.

\- End-to-end pipeline.

\- Historical retrieval.

\- Resolution APIs.

\- Verified-resolution retrieval.



The recorded test command was:



```cmd

python -m pytest --ignore=test\_gemini.py -v

```



Recorded result:



```text

79 passed, 2 warnings

Execution time: 59.28 seconds

```



The two warnings related to deprecated FastAPI startup-event handling.



They were non-blocking in that test run.



\### 1.13.3 Agent Evaluation



Agent tests validate expected functionality, structured output behavior, and selected diagnostic cases.



The evaluation covers aspects such as:



\- Bug category identification.

\- Severity and priority assignment.

\- Affected component identification.

\- Exception detection.

\- Error-message extraction.

\- Failure-file extraction.

\- Line-number extraction.

\- Duplicate classification.

\- Structured remediation output.



These tests provide evidence that the implemented logic behaves as expected for the tested cases.



However, passing functional tests does not establish general real-world diagnostic accuracy.



A comprehensive manually labelled benchmark for measuring actual agent accuracy has not yet been established.



\### 1.13.4 Historical Retrieval Quality Evaluation



The historical retrieval evaluation used eight selected representative queries.



Recorded results:



| Metric | Result |

|---|---:|

| Number of queries | 8 |

| Expected bug IDs ranked first | 8 |

| Recall@5 | 1.0 |

| Mean Reciprocal Rank (MRR) | 1.0 |

| Mean retrieval latency | Approximately 12.67 ms |

| Median retrieval latency | Approximately 12.49 ms |

| P95 retrieval latency | Approximately 14.70 ms |



\#### Recall@5



Recall@5 measures whether the expected relevant record is present in the top five retrieved results.



\\\[

Recall@5 =

\\frac{\\text{Relevant records retrieved in top 5}}

{\\text{Total relevant records}}

\\]



For the selected test queries, the expected relevant records were retrieved within the top five results.



\#### Mean Reciprocal Rank



MRR measures the ranking position of the first relevant result.



\\\[

MRR =

\\frac{1}{N}

\\sum\_{i=1}^{N}

\\frac{1}{rank\_i}

\\]



Where:



\- \\(N\\) is the number of queries.

\- \\(rank\_i\\) is the position of the first relevant result for query \\(i\\).



The recorded MRR of 1.0 means the expected result ranked first for every query in this selected evaluation set.



\*\*Evaluation limitation:\*\* only eight manually selected queries were used. These results demonstrate performance on the selected cases, not generalized retrieval quality across arbitrary bug reports.



\### 1.13.5 Insufficient-Evidence Evaluation



The system was tested using four unrelated queries to examine whether irrelevant searches would produce historical evidence.



Recorded result:



| Metric | Result |

|---|---:|

| Number of unrelated queries | 4 |

| Queries returning zero evidence | 4 |

| Zero-evidence rate | 100% |



This is a preliminary test of insufficient-evidence handling.



The sample size is small and should not be treated as a comprehensive false-positive evaluation.



\### 1.13.6 End-to-End Performance Evaluation



Three synthetic bug submissions were used to evaluate the end-to-end API workflow.



Recorded results:



| Metric | Result |

|---|---:|

| Number of test submissions | 3 |

| HTTP 201 responses | 3 |

| Completed pipelines | 3 |

| Mean execution time | 36.52 seconds |

| Median execution time | 39.57 seconds |

| Minimum execution time | 9.48 seconds |

| Maximum execution time | 60.51 seconds |



The three test submissions completed the end-to-end pipeline successfully.



\*\*Evaluation limitation:\*\* the sample size of three is too small to establish reliable production latency characteristics. The reported P95 for this small sample is effectively the observed maximum and should not be presented as a stable population estimate.



\### 1.13.7 Knowledge Base Scaling Evaluation



The historical vector retrieval implementation was also examined with different index sizes.



The inspected scaling work includes:



\- Actual historical index: 404 chunks.

\- Synthetic index: 1,000 vectors.

\- Synthetic index: 5,000 vectors.

\- Synthetic index: 10,000 vectors.



Synthetic data is useful for examining index behavior and approximate scaling characteristics.



However, synthetic scaling tests do not establish real-world semantic retrieval accuracy at those dataset sizes.



\### 1.13.8 Evaluation Summary



| Evaluation Area | Test Evidence | Interpretation |

|---|---|---|

| Automated tests | 79 passed | Functional tests passed in the recorded run |

| Historical retrieval | 8 selected queries | All expected records ranked first |

| Recall@5 | 1.0 | Relevant expected records found in top five for selected queries |

| MRR | 1.0 | Expected records ranked first in selected queries |

| Insufficient evidence | 4 unrelated queries | All returned zero evidence |

| End-to-end execution | 3 synthetic bugs | All completed with HTTP 201 |

| Retrieval scaling | 404, 1k, 5k, 10k vectors | Index behavior examined; larger datasets were synthetic |



\### 1.13.9 Evaluation Limitations



The following limitations must be considered when interpreting the evaluation:



1\. The historical retrieval evaluation contains only eight selected queries.

2\. The insufficient-evidence test contains only four queries.

3\. End-to-end performance was measured using only three synthetic bug reports.

4\. Synthetic vector indexes do not demonstrate semantic accuracy on real historical defects.

5\. Agent functional tests do not establish real-world root-cause accuracy.

6\. A comprehensive manually labelled agent benchmark is not available.

7\. The verified-resolution index currently contains zero approved fixes in the inspected project state.

8\. LLM-generated hypotheses and recommendations require developer review.

9\. Similarity scores are ranking signals and should not be treated as proof that two bugs have identical causes.

10\. The current evaluation does not establish production-scale reliability or performance.



\---



\## 1.14 Security, Reliability, and Error Handling



\### 1.14.1 Input Validation



The backend validates bug report fields and file uploads before processing.



This helps prevent malformed or unsupported input from entering the analysis workflow.



\### 1.14.2 File Handling



Uploaded files are validated by extension, size, and applicable content checks.



Files are stored using generated filenames, and attachment metadata includes a SHA-256 hash.



\### 1.14.3 Agent Failure Isolation



Individual agent execution is protected using exception handling.



A failure in one agent is recorded without automatically preventing the remaining agents from being attempted.



\### 1.14.4 Evidence Validation



The Root Cause and Remediation agents include safeguards against unsupported claims.



The implementation validates model-produced references against available trusted evidence.



Historical records and approved verified resolutions are treated as distinct evidence categories.



\### 1.14.5 Resolution Approval Limitation



The inspected approval/rejection workflow accepts approver identity fields from the client.



Authentication-based identity verification has not been established in the inspected implementation.



Therefore, the approval workflow should not be described as providing authenticated or independently verified approver identity.



\### 1.14.6 Secrets Management



API credentials are configured through environment variables.



The `.env` file must not be included in source-controlled documentation, screenshots, or public project submissions.



\---



\## 1.15 Current Implementation Status



The following table summarizes the implementation evidence inspected so far.



| Module | Implementation Status |

|---|---|

| Bug Submission Module | Implemented |

| Input and File Validation | Implemented |

| Bug ID Generation | Implemented |

| Historical Defect Database | Implemented |

| Historical Text Chunking | Implemented |

| Embedding Generation | Implemented |

| Historical FAISS Index | Implemented |

| Historical Similarity Retrieval | Implemented |

| Triage Agent | Implemented |

| Log Analysis Agent | Implemented |

| Root Cause Agent | Implemented |

| Duplicate Detection Agent | Implemented |

| Remediation Agent | Implemented |

| Sequential Agent Orchestration | Implemented |

| Agent Result Persistence | Implemented |

| Structured Diagnosis Display | Frontend component identified |

| Verified Resolution Workflow | Implemented; live growth demonstration pending |

| Verified Resolution Index | Implemented; currently empty in inspected state |

| Defect Analytics | Modules identified; detailed implementation verification pending |

| Automated Testing | Recorded test suite passed |

| Five-Scenario Final Demonstration | Pending |



\---



\## 1.16 Limitations of the Current System



The current implementation has several limitations.



\### 1.16.1 Dependence on Available Bug Information



The quality of diagnosis depends on the information provided in the bug report.



Incomplete descriptions, missing logs, and unavailable stack traces can reduce the amount of useful diagnostic evidence.



\### 1.16.2 Historical Dataset Coverage



The inspected historical dataset contains 100 Eclipse defects.



This is a limited dataset and may not cover every programming language, framework, project, or failure type.



\### 1.16.3 Embedding-Based Similarity



Semantic similarity identifies related textual patterns but cannot independently prove that two bugs have the same underlying cause.



Duplicate classification thresholds may require tuning using a larger labelled dataset.



\### 1.16.4 LLM Output Reliability



LLM-generated root-cause hypotheses and remediation suggestions may be incomplete or incorrect.



Developer validation remains necessary before implementing a suggested fix.



\### 1.16.5 Verified Resolution Coverage



The verified-resolution workflow is implemented, but the inspected verified index is currently empty.



Consequently, verified-fix retrieval has not yet been demonstrated using a populated live index.



\### 1.16.6 Evaluation Dataset Size



The current retrieval and end-to-end evaluations use small test samples.



Larger and manually labelled datasets are required for stronger accuracy and reliability claims.



\### 1.16.7 Approval Identity Verification



The inspected approval workflow does not establish authenticated approver identity.



This should be addressed before treating the workflow as a production-grade authorization system.



\---



\## 1.17 Future Enhancements



Potential future improvements include:



1\. Expand the historical defect dataset with additional software projects.

2\. Build a larger manually labelled evaluation dataset.

3\. Tune semantic similarity thresholds using measured precision and recall.

4\. Improve retrieval through hybrid semantic and keyword search.

5\. Add more programming-language-specific log parsers.

6\. Introduce authenticated developer and approver roles.

7\. Improve verified-resolution lifecycle management.

8\. Add monitoring for LLM latency, failures, and token usage.

9\. Improve handling of incomplete and noisy bug reports.

10\. Introduce more detailed analytics for recurring defect patterns.

11\. Evaluate agent accuracy using human-reviewed root-cause and remediation labels.

12\. Improve scalability through caching and optimized retrieval.

13\. Support additional historical defect sources.

14\. Introduce continuous evaluation as the knowledge base grows.



\---



\## 1.18 Conclusion



The Intelligent Bug Diagnosis Platform integrates bug submission, historical defect retrieval, rule-based analysis, embedding-based duplicate detection, and LLM-assisted diagnosis and remediation within a unified software debugging workflow.



The system uses React and Vite for its frontend, FastAPI for backend services, SQLite for persistent storage, FAISS for vector similarity search, SentenceTransformers for semantic embeddings, and the Groq API for LLM-based analysis.



Its five-agent architecture separates defect classification, log analysis, root-cause investigation, duplicate detection, and remediation into specialized components.



The RAG pipeline retrieves relevant historical defect information and provides contextual evidence to the language-model-based agents. A separate verified-resolution workflow is designed to incorporate approved and developer-confirmed fixes into a dedicated searchable knowledge base.



The recorded automated test run completed with 79 passing tests. Selected retrieval and end-to-end experiments also produced positive results. However, these results are based on limited test samples and should be interpreted accordingly.



Overall, the platform provides an integrated foundation for intelligent software defect diagnosis and fix recommendation assistance. Further validation with larger datasets, a populated verified-resolution knowledge base, authenticated approval controls, and broader real-world evaluation will strengthen its reliability and practical applicability.



\---



\## 1.19 Key Technical References Within the Project



The following project files are the primary implementation references for this documentation:



\### Frontend



\- `frontend/src/App.jsx`

\- `frontend/src/api.js`

\- `frontend/src/DiagnosisReport.jsx`

\- `frontend/src/components/analytics/AnalyticsDashboard.jsx`



\### Backend



\- `backend/main.py`

\- `backend/routes/bugs.py`

\- `backend/routes/resolutions.py`

\- `backend/routes/analytics.py`

\- `backend/app\_database.py`

\- `backend/database.py`



\### Agents



\- `backend/agents/triage\_agent.py`

\- `backend/agents/log\_analysis\_agent.py`

\- `backend/agents/root\_cause\_agent.py`

\- `backend/agents/duplicate\_detection\_agent.py`

\- `backend/agents/remediation\_agent.py`



\### RAG and Knowledge Base



\- `backend/chunking.py`

\- `backend/generate\_embeddings.py`

\- `backend/retrieval.py`

\- `backend/verified\_retrieval.py`

\- `backend/data/raw/eclipse/sample\_data.csv`

\- `backend/data/processed/historical\_bugs.db`

\- `backend/data/processed/bug\_chunks.faiss`

\- `backend/data/processed/bug\_metadata.json`

\- `backend/data/processed/verified\_fixes.faiss`

\- `backend/data/processed/verified\_fixes\_metadata.json`



\### Evaluation



\- `backend/tests/`

\- `backend/evaluate\_rag\_quality.py`

\- `backend/evaluate\_rag\_insufficient\_evidence.py`

\- `backend/evaluate\_e2e\_timing.py`

\- `backend/evaluate\_kb\_scaling.py`

\- `backend/e2e\_timing\_results.json`



\*\*Documentation note:\*\* File paths and implementation details above describe the inspected project structure. Exact database schemas, analytics calculations, and all resolution API contracts should be documented from their corresponding source files in their dedicated requirements.



