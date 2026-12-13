

\# 2. Overall System Architecture



\## 2.1 Introduction



The Intelligent Bug Diagnosis Platform follows a modular client-server architecture that integrates bug submission, historical defect retrieval, vector similarity search, multi-agent analysis, and structured diagnosis reporting.



The frontend is developed using React and Vite, while the backend uses Python and FastAPI. SQLite manages persistent application data, and FAISS provides similarity-based vector retrieval.



The architecture consists of six major components:



1\. Bug Submission Module.

2\. Historical Defect Knowledge Base.

3\. Vector Store.

4\. Multi-Agent Diagnosis System.

5\. Agent Orchestration Layer.

6\. Structured Findings Display.



\## 2.2 Overall Architecture Diagram



```text

&#x20;                 USER / DEVELOPER

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             |    React Frontend    |

&#x20;             |  Bug Submission Form |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             |   FastAPI Backend    |

&#x20;             | Validation and APIs  |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             | Bug Submission Module|

&#x20;             | Bug ID and Storage   |

&#x20;             +----------------------+

&#x20;                        |

&#x20;             +----------+----------+

&#x20;             |                     |

&#x20;             v                     v

&#x20;    +------------------+  +---------------------+

&#x20;    | Historical Defect|  | Verified Resolution |

&#x20;    | Knowledge Base   |  | Knowledge Base      |

&#x20;    +------------------+  +---------------------+

&#x20;             |                     |

&#x20;             v                     v

&#x20;    +------------------+  +---------------------+

&#x20;    | FAISS Vector     |  | Verified Fix Vector |

&#x20;    | Store            |  | Store                |

&#x20;    +------------------+  +---------------------+

&#x20;             |                     |

&#x20;             +----------+----------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             | Agent Orchestration  |

&#x20;             | Layer                |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             |     Triage Agent     |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             |  Log Analysis Agent  |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             |   Root Cause Agent   |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             | Duplicate Detection  |

&#x20;             | Agent                |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             |  Remediation Agent   |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             | Result Persistence   |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;             +----------------------+

&#x20;             | Structured Findings  |

&#x20;             | Display              |

&#x20;             +----------------------+

&#x20;                        |

&#x20;                        v

&#x20;                   USER REVIEW

```



\## 2.3 Bug Submission Module



The Bug Submission Module provides the interface through which developers submit software defects.



The frontend collects:



\- Bug title.

\- Project name.

\- Programming language.

\- Severity.

\- Bug description.

\- Stack trace.

\- Error logs.

\- Supporting attachments.



The backend processes submissions through the `POST /bugs` API.



\### Main responsibilities



1\. Accept bug report information.

2\. Validate required fields.

3\. Validate uploaded files.

4\. Generate a unique bug ID.

5\. Store the submitted report in SQLite.

6\. Store attachment metadata.

7\. Initiate the diagnosis workflow.



Each bug receives an identifier in the format:



`BUG-XXXXXXXX`



Supported attachment formats include `.txt`, `.log`, `.json`, `.csv`, and `.pdf`.



\*\*Implementation reference:\*\* `backend/routes/bugs.py`



\## 2.4 Historical Defect Knowledge Base



The Historical Defect Knowledge Base stores previously reported software defects.



The project uses an Eclipse historical defect dataset.



\*\*Dataset location:\*\*



`backend/data/raw/eclipse/sample\_data.csv`



\*\*Processed database:\*\*



`backend/data/processed/historical\_bugs.db`



The inspected dataset contains 100 historical bug records.



Historical defect information is preprocessed and divided into chunks containing:



\- Descriptions.

\- Comments.

\- Stack traces.



These records help the platform retrieve relevant historical defects when a new bug is submitted.



\### Responsibilities



\- Store historical defect information.

\- Provide relevant past bug reports.

\- Support semantic similarity search.

\- Supply historical evidence to the Root Cause and Remediation agents.



\## 2.5 Vector Store



The vector store enables semantic search over historical defect information.



The platform uses:



\- SentenceTransformer model: `all-MiniLM-L6-v2`

\- Vector database/index: FAISS

\- Index type: `IndexFlatIP`

\- Embedding dimension: 384



Historical text chunks are converted into normalized numerical embeddings.



FAISS compares the query embedding with stored embeddings to identify similar historical records.



Since the vectors are normalized, inner-product similarity corresponds to cosine similarity.



\### Stored files



```text

backend/data/processed/

&#x20;   bug\_chunks.faiss

&#x20;   bug\_metadata.json

```



The inspected historical index contains 404 chunks:



| Chunk Type | Count |

|---|---:|

| Description | 117 |

| Comments | 208 |

| Stack Trace | 79 |

| \*\*Total\*\* | \*\*404\*\* |



A separate vector index is maintained for approved and developer-confirmed resolutions.



\*\*Implementation references:\*\*

\- `backend/generate\_embeddings.py`

\- `backend/retrieval.py`

\- `backend/verified\_retrieval.py`



\## 2.6 Multi-Agent Diagnosis System



The platform uses five specialized agents to analyze submitted defects.



| Agent | Responsibility | Implementation |

|---|---|---|

| Triage Agent | Classifies bug category, severity, priority, and affected component | Rule-based |

| Log Analysis Agent | Extracts exceptions, error messages, and failure locations | Rule-based |

| Root Cause Agent | Generates possible root causes using diagnostic and historical evidence | Groq LLM |

| Duplicate Detection Agent | Identifies duplicate and related defects using semantic similarity | Embedding-based |

| Remediation Agent | Generates potential fixes and validation recommendations | Groq LLM |



\### Agent Workflow



\*\*Triage Agent:\*\* Performs initial bug classification and prioritization.



\*\*Log Analysis Agent:\*\* Examines stack traces and logs to extract technical failure information.



\*\*Root Cause Agent:\*\* Uses the submitted bug, earlier agent outputs, and retrieved evidence to generate root-cause hypotheses.



\*\*Duplicate Detection Agent:\*\* Compares the submitted bug with historical defects, previously submitted bugs, and available verified resolutions.



\*\*Remediation Agent:\*\* Generates actionable fix recommendations and testing guidance using the collected diagnostic information.



The Root Cause and Remediation agents use the Groq API. The Triage and Log Analysis agents use rule-based processing, while Duplicate Detection uses embedding similarity.



\## 2.7 Agent Orchestration Layer



The orchestration layer coordinates the execution of all five agents.



It is implemented in:



`backend/routes/bugs.py`



\### Processing sequence



1\. Receive and validate the bug report.

2\. Store the bug report.

3\. Retrieve similar historical defects.

4\. Retrieve approved verified resolutions, if available.

5\. Execute the Triage Agent.

6\. Execute the Log Analysis Agent.

7\. Pass triage, log analysis, and retrieved evidence to the Root Cause Agent.

8\. Execute the Duplicate Detection Agent.

9\. Pass the previous agent outputs to the Remediation Agent.

10\. Store the agent results and execution statuses.

11\. Return the combined diagnosis response.



\### Execution and error handling



The agents execute sequentially so that later agents can use earlier results.



Each agent has individual exception handling. If one agent fails, the remaining agents are still attempted.



The overall orchestration status is:



| Condition | Status |

|---|---|

| All agents complete successfully | `completed` |

| All agents fail | `failed` |

| Partial success | `partial` |



\## 2.8 Structured Findings Display



The Structured Findings Display presents the diagnosis results to the developer through the React frontend.



The identified component is:



`frontend/src/DiagnosisReport.jsx`



It displays the structured results returned by the backend, including available agent findings, diagnostic evidence, duplicate information, and remediation recommendations.



The frontend communicates with the backend through:



`frontend/src/api.js`



The main application integrates the frontend modules through:



`frontend/src/App.jsx`



The purpose of this component is to make the diagnostic results understandable and help developers review the findings before applying any suggested fix.



\## 2.9 Database and Persistence



SQLite is used to persist application information.



The backend stores submitted bug reports, attachment metadata, agent analysis context, execution statuses, and resolution-related information.



The historical defect database and application database serve different purposes.



\- Historical database: stores imported historical defects.

\- Application database: stores newly submitted bugs, analysis results, and resolution workflow information.



The verified-resolution index is maintained separately from the historical defect vector index.



\## 2.10 End-to-End Architecture Flow



The complete system operates as follows:



1\. A developer submits a bug through the React frontend.

2\. FastAPI validates the report and attachments.

3\. The backend generates a bug ID and stores the submission.

4\. Historical defects are retrieved using FAISS.

5\. Approved verified resolutions are retrieved from the separate index, if available.

6\. The five agents execute through the orchestration layer.

7\. Agent results are persisted in SQLite.

8\. The backend returns the structured diagnosis response.

9\. The React frontend displays the findings.

10\. The developer reviews the diagnosis and proposed remediation.



\## 2.11 Conclusion



The platform uses a modular architecture that combines frontend interaction, backend processing, historical defect retrieval, vector similarity search, and multi-agent diagnosis.



The Bug Submission Module collects and validates defects, while the Historical Defect Knowledge Base and vector store provide relevant past information.



The five specialized agents perform classification, log analysis, root-cause investigation, duplicate detection, and remediation. The orchestration layer coordinates these activities and manages their outputs.



Finally, the Structured Findings Display presents the diagnostic results to developers in an organized format.



This architecture provides an integrated foundation for software defect diagnosis and fix recommendation assistance.

```



\*\*Implementation note:\*\* The architecture and execution sequence above reflect the inspected code. The verified-resolution index exists as a separate component, but it currently contains zero approved fixes in the inspected project state.

