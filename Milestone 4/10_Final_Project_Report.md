

\# FINAL PROJECT REPORT



\# Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance



\*\*Program:\*\* Infosys Springboard Virtual Internship Program



\## 1. Abstract



Software debugging is an important but time-consuming activity in software development. Developers often need to examine bug descriptions, stack traces, error logs, and historical defect records to identify the cause of a problem and determine an appropriate solution.



The Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance is an AI-assisted software debugging system designed to automate and support important stages of defect analysis.



The platform combines Retrieval-Augmented Generation (RAG), semantic similarity search, and a multi-agent architecture. It uses historical defect information to identify related issues and specialized agents to perform bug classification, log analysis, root-cause investigation, duplicate detection, and remediation recommendation.



The system is developed using React, FastAPI, Python, SQLite, FAISS, SentenceTransformers, and Groq LLM services.



The platform aims to reduce manual investigation effort, improve access to historical debugging knowledge, and provide developers with structured diagnostic findings and potential fixes.



\## 2. Problem Statement



Software projects frequently encounter defects such as runtime exceptions, incorrect application behavior, performance problems, compatibility issues, and security-related problems.



Investigating these defects manually involves several activities:



\- Understanding the submitted bug report.

\- Examining stack traces and error logs.

\- Identifying the affected software component.

\- Searching historical defect records.

\- Determining whether a similar issue was reported previously.

\- Identifying the possible root cause.

\- Developing and validating a suitable fix.



These activities can require considerable developer effort, particularly when historical debugging information is distributed across multiple records.



Traditional bug-tracking systems primarily help record and manage defects but may not provide integrated semantic retrieval, automated diagnostic analysis, and evidence-based remediation recommendations.



Therefore, there is a need for an intelligent platform that combines historical defect retrieval and automated multi-stage analysis to assist developers during software debugging.



\## 3. Project Objectives



The main objectives are:



1\. Develop a web-based platform for submitting and managing software bug reports.

2\. Implement automatic bug classification and prioritization.

3\. Extract useful technical information from stack traces and error logs.

4\. Build a historical defect knowledge base for retrieving similar issues.

5\. Apply semantic similarity techniques to identify duplicate and related defects.

6\. Use LLM-based agents to investigate possible root causes.

7\. Generate potential remediation steps and validation recommendations.

8\. Maintain structured analysis results for future reference.

9\. Support a verified-resolution workflow for incorporating confirmed fixes.

10\. Provide a clear interface for displaying diagnostic findings.



\## 4. System Architecture



The platform follows a modular client-server architecture.



\### 4.1 Major Components



\*\*1. Bug Submission Module\*\*



The React frontend provides a form for submitting bug reports. The FastAPI backend validates the submitted information, processes attachments, generates a unique bug ID, and stores the report.



\*\*2. Historical Defect Knowledge Base\*\*



Historical Eclipse defect records are processed and stored for semantic retrieval. The inspected dataset contains 100 historical bug records.



\*\*3. Vector Store\*\*



SentenceTransformer embeddings are stored in FAISS indexes. The historical vector index enables semantic retrieval of relevant defect information.



\*\*4. Multi-Agent Diagnosis System\*\*



Five specialized agents perform different stages of bug analysis:



\- Triage Agent.

\- Log Analysis Agent.

\- Root Cause Agent.

\- Duplicate Detection Agent.

\- Remediation Agent.



\*\*5. Orchestration Layer\*\*



The backend coordinates agent execution, passes outputs between agents, handles failures, and stores the combined diagnosis context.



\*\*6. Structured Findings Display\*\*



The React frontend displays the available diagnostic findings, historical matches, duplicate information, and remediation recommendations.



\### 4.2 Architecture Diagram



```text

&#x20;                 USER / DEVELOPER

&#x20;                        |

&#x20;                        v

&#x20;               React Frontend

&#x20;                        |

&#x20;                        v

&#x20;                FastAPI Backend

&#x20;                        |

&#x20;                        v

&#x20;              Bug Submission Module

&#x20;                        |

&#x20;             +----------+----------+

&#x20;             |                     |

&#x20;             v                     v

&#x20;      Historical Defect      Verified Resolution

&#x20;      Knowledge Base         Knowledge Base

&#x20;             |                     |

&#x20;             v                     v

&#x20;       FAISS Vector Store    Verified Fix Index

&#x20;             |                     |

&#x20;             +----------+----------+

&#x20;                        |

&#x20;                        v

&#x20;              Agent Orchestration

&#x20;                        |

&#x20;             +----------+----------+

&#x20;             |                     |

&#x20;             v                     v

&#x20;        Triage Agent        Log Analysis Agent

&#x20;             |                     |

&#x20;             +----------+----------+

&#x20;                        |

&#x20;                        v

&#x20;                 Root Cause Agent

&#x20;                        |

&#x20;                        v

&#x20;             Duplicate Detection Agent

&#x20;                        |

&#x20;                        v

&#x20;                 Remediation Agent

&#x20;                        |

&#x20;                        v

&#x20;               Result Persistence

&#x20;                        |

&#x20;                        v

&#x20;            Structured Findings Display

&#x20;                        |

&#x20;                        v

&#x20;                   Developer

```



\## 5. Technology Stack



| Technology | Purpose |

|---|---|

| React | Frontend user interface |

| Vite | Frontend development and build tool |

| Python | Backend implementation |

| FastAPI | REST API development |

| SQLite | Structured data persistence |

| FAISS | Vector similarity search |

| SentenceTransformers | Text embedding generation |

| `all-MiniLM-L6-v2` | Embedding model |

| Groq API | LLM-based agent processing |

| Pydantic | Structured data validation |

| Uvicorn | Backend application server |



The configured Groq model is controlled through the `GROQ\_MODEL` environment variable. The inspected default is `openai/gpt-oss-120b`.



\## 6. System Implementation



\### 6.1 Bug Submission and Validation



The bug submission module accepts:



\- Bug title.

\- Project name.

\- Programming language.

\- Severity.

\- Description.

\- Stack trace.

\- Error logs.

\- Supporting attachments.



The backend validates the required fields and uploaded files before storing the report.



Each submitted bug receives an identifier in the format:



`BUG-XXXXXXXX`



The application stores bug information and attachment metadata in SQLite.



\### 6.2 Historical Defect Processing



The platform uses an Eclipse historical defect dataset.



The dataset is processed into three main text categories:



\- Descriptions.

\- Comments.

\- Stack traces.



The chunking configuration uses a chunk size of 1800 characters and an overlap of 250 characters.



The inspected processing results are:



| Chunk Type | Count |

|---|---:|

| Description | 117 |

| Comments | 208 |

| Stack trace | 79 |

| \*\*Total\*\* | \*\*404\*\* |



\### 6.3 Embedding and Vector Indexing



The platform uses `all-MiniLM-L6-v2` to generate 384-dimensional embeddings.



The vectors are normalized and indexed using FAISS `IndexFlatIP`.



The generated artifacts include:



\- `bug\_chunks.faiss`

\- `bug\_metadata.json`



These files support semantic retrieval of relevant historical defect records.



\### 6.4 Multi-Agent Implementation



The platform contains five specialized agents.



| Agent | Implementation Approach | Main Function |

|---|---|---|

| Triage | Rule-based | Classifies defect category, severity, priority, and component |

| Log Analysis | Rule-based | Extracts exceptions and probable failure locations |

| Root Cause | Groq LLM | Generates possible root-cause explanations |

| Duplicate Detection | Embedding-based | Identifies duplicate and related defects |

| Remediation | Groq LLM | Generates potential fixes and testing recommendations |



The agents execute sequentially through the orchestration layer.



Triage and Log Analysis provide initial diagnostic information. Root Cause uses these findings and retrieved evidence. Duplicate Detection independently compares the bug with available records. Remediation combines the earlier findings to produce recommendations.



\### 6.5 Database and Resolution Management



SQLite maintains submitted bug reports, attachment metadata, triage results, and agent execution context.



The platform also implements a resolution workflow.



Only resolutions satisfying both conditions are eligible for verified indexing:



\- `approval\_status = 'approved'`

\- `developer\_confirmed = 1`



Eligible resolutions are converted into embeddings and stored in a separate FAISS index.



The indexing workflow is implemented, but the inspected verified-resolution index currently contains zero approved fixes.



\## 7. Results and Implementation Outcomes



The project has achieved the following implementation outcomes:



| Module | Implementation Outcome |

|---|---|

| Bug Submission | Bug submission, validation, ID generation, and persistence implemented |

| Historical Dataset | 100 historical defects processed |

| Chunking | 404 text chunks generated |

| Embedding Generation | 384-dimensional normalized embeddings generated |

| Vector Retrieval | FAISS-based historical retrieval implemented |

| Triage Agent | Rule-based classification implemented |

| Log Analysis Agent | Multi-language log parsing implemented |

| Root Cause Agent | Groq-based root-cause analysis implemented |

| Duplicate Detection | Semantic similarity-based classification implemented |

| Remediation Agent | LLM-based fix recommendations implemented |

| Orchestration | Sequential multi-agent execution implemented |

| Resolution Workflow | Submission, approval, and verified-indexing workflow implemented |

| Analytics | Backend analytics and frontend dashboard modules implemented |



\### Example Diagnosis



A representative test submission involved:



\*\*Bug title:\*\* NullPointerException during user login.



The system generated a bug ID and returned diagnostic findings including:



\- Bug category: Functional.

\- Severity: High.

\- Priority: P1.

\- Affected component: Authentication.

\- Exception type: NullPointerException.

\- Failure file: LoginService.java.

\- Failure line: 42.



The example demonstrates how bug classification and log analysis findings can be combined into a structured diagnosis.



These findings represent the tested example, not a guarantee that every submitted bug will produce the same level of diagnostic detail.



\## 8. Evaluation and Testing



The platform was evaluated through automated tests, historical retrieval experiments, and end-to-end bug submission tests.



\### 8.1 Automated Testing



The executed test command was:



`python -m pytest --ignore=test\_gemini.py -v`



\*\*Observed result:\*\*



| Metric | Result |

|---|---:|

| Passed tests | 79 |

| Warnings | 2 |

| Test execution time | 59.28 seconds |



The tests covered implemented backend functionality, agent behavior, and related processing components.



\### 8.2 Historical Retrieval Evaluation



Eight selected representative queries were used to evaluate historical defect retrieval.



| Metric | Result |

|---|---:|

| Recall@5 | 1.00 |

| Mean Reciprocal Rank | 1.00 |

| Mean latency | 12.67 ms |

| Median latency | 12.49 ms |

| P95 latency | 14.70 ms |



All expected historical bug IDs ranked first for the selected queries.



These results demonstrate successful retrieval on the tested examples, but the small evaluation set does not establish general retrieval accuracy.



\### 8.3 Insufficient-Evidence Testing



Four unrelated queries were tested to examine whether the retrieval system returned irrelevant evidence.



All four produced zero evidence under the tested conditions.



This is a preliminary result and requires testing on a larger dataset.



\### 8.4 End-to-End Testing



Three synthetic bug submissions were tested through the API.



| Metric | Result |

|---|---:|

| Successful HTTP responses | 3/3 |

| Completed orchestration workflows | 3/3 |

| Mean execution time | 36.52 seconds |

| Median execution time | 39.57 seconds |

| Maximum execution time | 60.51 seconds |



The test confirms successful execution for the three selected submissions. The small sample is insufficient for estimating production-scale performance.



\## 9. Limitations



The current implementation has the following limitations:



1\. \*\*Limited historical dataset:\*\* The inspected historical knowledge base contains 100 defect records, which limits the diversity of available historical evidence.



2\. \*\*LLM dependency:\*\* Root Cause and Remediation depend on external Groq API availability and configured credentials.



3\. \*\*Diagnostic uncertainty:\*\* Generated root causes and fixes are suggestions that require developer review and validation.



4\. \*\*Similarity limitations:\*\* Semantically similar bugs may have different underlying causes. Similarity scores alone cannot establish that two defects are identical.



5\. \*\*Limited evaluation dataset:\*\* Retrieval and end-to-end performance results are based on small test samples.



6\. \*\*Verified knowledge base population:\*\* The verified-resolution indexing workflow is implemented, but the inspected index currently contains no approved fixes.



7\. \*\*Production readiness:\*\* The current setup is intended for local development and demonstration. Production deployment would require additional security, authentication, monitoring, and operational configuration.



8\. \*\*Agent accuracy benchmarking:\*\* A large manually labelled benchmark for root-cause and remediation accuracy has not yet been established.



\## 10. Future Scope



The platform can be enhanced through the following improvements:



\- Expand the historical defect dataset using additional open-source repositories.

\- Add more programming languages and advanced log parsers.

\- Incorporate developer-confirmed resolutions into the verified knowledge base.

\- Improve duplicate detection through larger labelled datasets and threshold calibration.

\- Introduce automated regression-test generation and validation.

\- Add authenticated developer and approver roles.

\- Improve defect analytics and visualization.

\- Evaluate agent accuracy using manually verified ground-truth datasets.

\- Optimize LLM calls and orchestration latency.

\- Deploy the platform using production-grade infrastructure.

\- Introduce feedback mechanisms to improve future diagnosis recommendations.



\## 11. Conclusion



The Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance demonstrates how semantic retrieval, multi-agent processing, and LLM-based analysis can be integrated into a software debugging workflow.



The system accepts bug reports, retrieves relevant historical defects, analyzes logs, classifies defects, investigates possible root causes, identifies duplicate issues, and generates potential remediation recommendations.



The implementation combines React, FastAPI, SQLite, FAISS, SentenceTransformers, and Groq services to provide an integrated diagnosis platform.



Testing demonstrates successful execution of the implemented backend workflows and historical retrieval on selected evaluation examples. The system also provides a foundation for incorporating approved and developer-confirmed resolutions into a separate verified knowledge base.



Although further evaluation, knowledge-base expansion, and production-readiness improvements are required, the project establishes a practical foundation for AI-assisted software defect diagnosis and fix recommendation.



