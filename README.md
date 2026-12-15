# Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance

**Infosys Springboard Virtual Internship Program**\
**Domain:** Artificial Intelligence · Machine Learning · Software
Engineering · NLP · Retrieval-Augmented Generation

A web-based AI-assisted debugging platform that accepts software bug
reports, analyzes stack traces and error logs, retrieves semantically
related historical defects, coordinates five specialized diagnosis
agents, and presents evidence-supported root-cause hypotheses and fix
recommendations.

> **Important:** The platform is a developer decision-support tool.
> Root-cause findings are hypotheses and remediation outputs are
> suggestions. Developers must review the evidence, inspect the code,
> implement changes, and run appropriate tests before accepting a fix.

------------------------------------------------------------------------

## Table of Contents

-   [Project Overview](#project-overview)
-   [Objectives](#objectives)
-   [Features](#features)
-   [System Architecture](#system-architecture)
-   [Five-Agent Diagnosis Pipeline](#five-agent-diagnosis-pipeline)
-   [Retrieval-Augmented Generation Knowledge
    Base](#retrieval-augmented-generation-knowledge-base)
-   [Verified Resolution Workflow](#verified-resolution-workflow)
-   [Technology Stack](#technology-stack)
-   [Project Structure](#project-structure)
-   [Installation and Local Setup](#installation-and-local-setup)
-   [Configuration](#configuration)
-   [Running the Application](#running-the-application)
-   [Authentication](#authentication)
-   [API Overview](#api-overview)
-   [Testing and Evaluation](#testing-and-evaluation)
-   [Deployment](#deployment)
-   [Security and Operational Notes](#security-and-operational-notes)
-   [Known Limitations](#known-limitations)
-   [Future Enhancements](#future-enhancements)
-   [Project Information](#project-information)

------------------------------------------------------------------------

## Project Overview

Software debugging often requires developers to manually inspect bug
descriptions, stack traces, application logs, source-code locations, and
previously reported defects. These activities can be repetitive and
time-consuming, particularly when similar issues have appeared in
earlier releases or other projects.

The **Intelligent Bug Diagnosis Platform with Fix Recommendation
Assistance** brings several debugging-support activities into one
workflow. A developer submits a bug report and supporting evidence
through a React interface. The FastAPI backend validates and stores the
report, retrieves relevant historical defects, executes specialized
analysis agents, and returns a structured diagnosis report.

The platform combines:

-   Rule-based bug triage.
-   Stack trace and error-log parsing.
-   Sentence-transformer embeddings.
-   FAISS vector similarity search.
-   Retrieval-Augmented Generation (RAG).
-   LLM-assisted root-cause hypothesis generation.
-   Semantic duplicate and related-issue detection.
-   LLM-assisted remediation recommendations.
-   Defect analytics and structured reporting.
-   A separate workflow for developer-confirmed and approved
    resolutions.

## Objectives

1.  Provide a centralized web interface for submitting and managing
    software bug reports.
2.  Validate bug descriptions, severity, stack traces, logs, and
    supporting attachments.
3.  Classify bugs and estimate their priority and affected component.
4.  Extract technical evidence from stack traces and application logs.
5.  Build a searchable historical defect knowledge base.
6.  Retrieve semantically similar defects using embeddings and vector
    search.
7.  Generate evidence-grounded root-cause hypotheses.
8.  Identify likely duplicate and related issues.
9.  Recommend possible fixes and validation steps.
10. Present diagnostic results and defect analytics in a structured
    interface.
11. Support controlled reuse of developer-confirmed and approved
    resolutions.

------------------------------------------------------------------------

## Features

### Bug submission and management

-   Submit bug title, project name, programming language, severity, and
    description.
-   Include stack traces and error logs.
-   Upload supporting `.txt`, `.log`, `.json`, `.csv`, and `.pdf` files.
-   Validate file extensions and content formats.
-   Enforce a maximum of 5 files, 10 MB per file, and 25 MB total upload
    size.
-   Generate unique identifiers in the `BUG-XXXXXXXX` format.
-   Store submitted reports, attachment metadata, and analysis context
    in SQLite.
-   List recent bug reports and retrieve a report by its bug ID.

### Intelligent diagnosis

-   Automatically classify and prioritize submitted defects.
-   Parse exceptions, messages, files, classes, methods, and line
    numbers from logs.
-   Retrieve related historical defects.
-   Generate possible root causes with supporting evidence and
    confidence information.
-   Identify likely duplicates and related issues.
-   Generate fix suggestions, implementation guidance, and validation
    steps.
-   Track individual agent statuses and overall orchestration status.

### Dashboard and reporting

-   Login-protected application access.
-   Dashboard and submitted bug views.
-   Structured diagnosis report for a submitted bug.
-   Analytics views for defect patterns and summaries.
-   Resolution management workflow.
-   Logout and protected-page access handling.

------------------------------------------------------------------------

## System Architecture

The application follows a modular client-server architecture. The React
frontend communicates with the FastAPI backend through REST APIs. The
backend coordinates database operations, historical retrieval, agent
execution, and reporting.

``` mermaid
flowchart TD
    U["Developer"] --> FE["React + Vite Frontend"]
    FE --> API["FastAPI REST API"]
    API --> AUTH["Authentication and Request Validation"]
    AUTH --> DB["Application SQLite Database"]
    AUTH --> ORCH["Bug Diagnosis Orchestrator"]

    DATA["Eclipse Historical Dataset"] --> PRE["Cleaning and Chunking"]
    PRE --> EMB["SentenceTransformer Embeddings"]
    EMB --> FAISS["FAISS Historical Vector Index"]
    FAISS --> RET["Historical Retrieval"]

    ORCH --> TRI["Triage Agent"]
    ORCH --> LOG["Log Analysis Agent"]
    TRI --> CTX["Shared Diagnosis Context"]
    LOG --> CTX
    RET --> RCA["Root Cause Agent"]
    CTX --> RCA
    RET --> DUP["Duplicate Detection Agent"]
    CTX --> DUP
    RCA --> REM["Remediation Agent"]
    DUP --> REM

    VR["Approved Resolution Records"] --> VIDX["Verified Resolution Index"]
    VIDX --> RCA
    VIDX --> DUP
    VIDX --> REM

    REM --> REPORT["Structured Diagnosis Report"]
    REPORT --> STORE["Persisted Agent Context"]
    STORE --> UI["Diagnosis Report and Analytics UI"]
    UI --> U
```

### Main architecture components

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  React frontend                      Bug submission, dashboard,
                                      diagnosis report, analytics, and
                                      resolution views

  FastAPI backend                     REST endpoints, request processing,
                                      validation, and orchestration

  Authentication module               Password verification and signed
                                      access-token handling

  Application database                Stores bug reports, attachments
                                      metadata, agent results, and
                                      resolution records

  Historical defect database          Stores imported historical bug
                                      records and chunks

  Embedding engine                    Converts bug text into semantic
                                      vectors

  FAISS index                         Retrieves semantically similar
                                      historical defect chunks

  Multi-agent orchestrator            Executes the five agents and
                                      combines their outputs

  Verified-resolution index           Stores vectors for eligible
                                      approved fixes

  Analytics module                    Computes defect summaries and
                                      exposes analytics to the frontend
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## Five-Agent Diagnosis Pipeline

The platform uses five specialized agents. They do not all use the same
technique: the Triage and Log Analysis agents are rule-based, Duplicate
Detection uses embeddings, and Root Cause and Remediation use the
configured Groq LLM service.

### 1. Triage Agent

**Implementation:** Rule-based\
**Module:** `backend/agents/triage_agent.py`

Responsibilities:

-   Analyze the submitted title, description, project, language, and
    reported severity.
-   Classify the bug category.
-   Assess severity and priority.
-   Identify the potentially affected component.
-   Return confidence, reasoning, evidence, and missing-information
    fields.

Priority mapping:

  Severity   Priority
  ---------- ----------
  Critical   P0
  High       P1
  Medium     P2
  Low        P3

The agent uses deterministic keyword and pattern rules rather than an
LLM prompt.

### 2. Log Analysis Agent

**Implementation:** Rule-based\
**Module:** `backend/agents/log_analysis_agent.py`

Responsibilities:

-   Examine stack traces and error logs.
-   Detect exception types and error messages.
-   Extract candidate failure files, classes, methods, and line numbers.
-   Build a probable code path.
-   Return structured technical evidence and missing-information
    details.

The parser includes patterns for common Java, Python, JavaScript, .NET,
and Go stack-trace formats. A parsed stack frame is a candidate failure
location; it is not, by itself, proof of the root cause.

### 3. Root Cause Agent

**Implementation:** LLM-based\
**Module:** `backend/agents/root_cause_agent.py`

Responsibilities:

-   Combine the original report, triage output, and log-analysis
    findings.
-   Review retrieved historical defects and eligible verified
    resolutions.
-   Generate probable root-cause hypotheses.
-   Explain the reasoning and supporting evidence.
-   Report confidence and missing information.
-   Distinguish current report evidence from historical evidence and
    verified-resolution evidence.

The agent uses the configured Groq API model. Its structured output is
parsed and validated before being returned.

### 4. Duplicate Detection Agent

**Implementation:** Embedding-based\
**Module:** `backend/agents/duplicate_detection_agent.py`

Responsibilities:

-   Compare the incoming report with historical defects and previously
    submitted reports.
-   Use semantic similarity to rank potential matches.
-   Return matching bug IDs, similarity scores, and match information.
-   Classify likely duplicates and related issues using configured
    thresholds.

Default classification thresholds:

  Similarity score         Classification
  ------------------------ -------------------------------------
  `>= 0.82`                Likely duplicate
  `>= 0.62` and `< 0.82`   Related issue
  `< 0.62`                 No duplicate/related classification

These are application-level thresholds. Similarity does not prove that
two defects have the same underlying cause.

### 5. Remediation Agent

**Implementation:** LLM-based\
**Module:** `backend/agents/remediation_agent.py`

Responsibilities:

-   Use triage, log analysis, root-cause findings, duplicate matches,
    and retrieved evidence.
-   Generate possible corrective actions.
-   Provide implementation guidance where sufficient information exists.
-   Suggest validation and regression-testing steps.
-   Identify evidence types and limitations.
-   Avoid presenting unverified historical suggestions as confirmed
    fixes.

The output is structured and validated. Recommendations require
developer review and testing.

### Orchestration sequence

The inspected implementation executes the agents sequentially and
records individual execution status.

1.  Accept and validate the submitted bug.
2.  Store the original report and attachment metadata.
3.  Execute Triage and Log Analysis.
4.  Retrieve historical defect evidence.
5.  Execute Root Cause Analysis.
6.  Execute Duplicate Detection.
7.  Execute Remediation.
8.  Combine and persist agent outputs.
9.  Return the diagnosis data to the frontend.

The overall orchestration status distinguishes complete, partial, and
failed execution. A failure in one agent is recorded separately so the
original submission and other available findings are not silently
discarded.

------------------------------------------------------------------------

## Retrieval-Augmented Generation Knowledge Base

The historical defect knowledge base provides additional context to the
diagnosis pipeline.

### Data source and processing

The inspected project uses an Eclipse sample dataset:

``` text
backend/data/raw/eclipse/sample_data.csv
```

The processed historical database is:

``` text
backend/data/processed/historical_bugs.db
```

The inspected dataset contains 100 historical bug records. The
processing pipeline extracts descriptions, comments, and stack traces,
divides them into chunks, generates embeddings, and creates a FAISS
index.

``` mermaid
flowchart TD
    A["Eclipse Historical Bug Dataset"] --> B["Data Loading and Cleaning"]
    B --> C["Description, Comment, and Stack Trace Extraction"]
    C --> D["Text Chunking"]
    D --> E["SentenceTransformer Embeddings"]
    E --> F["FAISS Index"]
    F --> G["Semantic Similarity Retrieval"]
    G --> H["Historical Evidence for Diagnosis Agents"]
```

### Chunking and embedding configuration

  Item                         Inspected configuration/result
  -------------------------- --------------------------------
  Historical bug records                                  100
  Chunk size                                 1,800 characters
  Chunk overlap                                250 characters
  Description chunks                                      117
  Comment chunks                                          208
  Stack-trace chunks                                       79
  **Total indexed chunks**                            **404**
  Embedding model                          `all-MiniLM-L6-v2`
  Embedding dimensions                                    384
  Embedding batch size                                     32
  Vector index                            FAISS `IndexFlatIP`

Embeddings are normalized before indexing. For normalized vectors,
inner-product search is equivalent to cosine similarity.

### Retrieval artifacts

``` text
backend/data/processed/
├── bug_chunks.faiss
└── bug_metadata.json
```

The FAISS index stores vectors. The JSON metadata maps retrieved vectors
back to their source bug, project, component, chunk type, and text.

### Retrieval behavior

-   The query is embedded using the same SentenceTransformer model.
-   FAISS retrieves the nearest historical chunks.
-   Metadata is used to identify and group the corresponding historical
    defects.
-   Retrieval filters and ranking adjustments are applied before results
    are passed to downstream agents.
-   The default retrieval count is `top_k=5`.

Historical matches provide supporting context. They should not be
interpreted as proof that a new bug has the same cause or solution as a
retrieved record.

------------------------------------------------------------------------

## Verified Resolution Workflow

In addition to ordinary historical defects, the platform implements a
separate workflow for developer-confirmed and approved resolutions.

### Workflow

1.  A developer submits resolution details for a bug.
2.  The resolution records the root cause, resolution, confirmed fix,
    validation notes, and developer information.
3.  The record goes through the approval workflow.
4.  Only eligible records are included in the verified-resolution index.
5.  The indexing process creates embeddings and updates the separate
    FAISS index and metadata.
6.  Later bug reports can retrieve eligible verified resolutions as
    additional evidence.

A resolution is eligible for verified indexing only when:

``` text
approval_status = 'approved'
developer_confirmed = 1
```

### Indexing safeguards

The implementation includes:

-   Content hashing.
-   Temporary file generation.
-   Index and metadata count verification.
-   Atomic file replacement.
-   Index-status updates.
-   Retrieval-cache clearing.

### Important status qualification

The resolution submission, approval/rejection, and indexing workflow is
implemented. In the inspected project documentation snapshot, however,
the verified-resolution index contained **zero approved fixes**.
Therefore, the workflow should not be described as having a populated
verified-fix knowledge base unless a later live test confirms that
approved fixes have been indexed and retrieved.

------------------------------------------------------------------------

## Technology Stack

  -----------------------------------------------------------------------
  Layer                   Technology              Purpose
  ----------------------- ----------------------- -----------------------
  Frontend                React                   User interface

  Frontend tooling        Vite                    Development server and
                                                  production build

  Frontend language       JavaScript              UI and application
                                                  logic

  Backend language        Python                  Backend and AI/ML logic

  API framework           FastAPI                 REST API

  ASGI server             Uvicorn                 Backend execution

  Data validation         Pydantic                Request and response
                                                  schemas

  Application database    SQLite                  Bug reports, agent
                                                  context, and
                                                  resolutions

  Historical vector       FAISS                   Similarity search
  search                                          

  Embedding framework     Sentence Transformers   Semantic embeddings

  Embedding model         `all-MiniLM-L6-v2`      Text representation

  ML runtime              PyTorch                 Embedding model
                                                  execution

  Data processing         Pandas, NumPy           Dataset processing and
                                                  numerical operations

  LLM provider            Groq API                Root-cause and
                                                  remediation generation

  Version control         Git and GitHub          Source control

  Deployment              Vercel + Cloudflare     Frontend hosting and
                          Quick Tunnel            temporary backend
                                                  exposure
  -----------------------------------------------------------------------

------------------------------------------------------------------------
## 📂 Project Development – Milestone 1

**Milestone 1: Foundation & Bug Understanding**

Duration: November 6 – November 15, 2026

Milestone 1 focuses on understanding software defect analysis, designing the overall system architecture, developing the bug submission module, and creating the historical defect knowledge base.

### M1.1 – Research and Technology Understanding

Research activities include:

- Understanding software defect analysis workflows.
- Studying Retrieval-Augmented Generation (RAG) architecture.
- Understanding semantic similarity and sentence embeddings.
- Exploring vector search and retrieval pipelines.
- Studying publicly available Mozilla, Apache, and Eclipse bug report datasets.
- Identifying appropriate technologies and development approaches.

### M1.2 – System Architecture Design

Designed the overall platform architecture, including:

- Overall system architecture.
- Five specialized AI agents and their responsibilities.
- Multi-agent orchestration approach.
- Bug report database schema.
- Historical defect knowledge base schema.
- End-to-end information flow.
- Integration between bug submission, storage, and retrieval modules.

### M1.3 – Bug Submission Module

Developed the foundation for accepting and storing software bug reports.

**Key Features:**

- Submit bug reports through API requests.
- Accept structured bug information.
- Capture bug title and description.
- Store project name and programming language.
- Record severity information.
- Accept stack traces and error-related information.
- Generate unique bug IDs.
- Validate incoming request data.
- Store submitted bug reports in the database.
- Retrieve individual bug reports using their IDs.

**Implemented API Endpoints:**

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Root endpoint |
| GET | `/api/health` | Backend health check |
| POST | `/api/bugs` | Submit a new bug |
| GET | `/api/bugs/{bug_id}` | Retrieve a submitted bug |

**Example Bug Submission:**

```json
{
  "title": "NullPointerException during user login",
  "project_name": "BugDiagnosisTest",
  "programming_language": "Java",
  "severity": "High",
  "description": "Application crashes with NullPointerException when a user submits the login form with valid credentials.",
  "stack_trace": "java.lang.NullPointerException..."
}
```

Example generated bug ID:

`BUG-1BFAFBB3`

### M1.4 – Historical Defect Knowledge Base

Developed the foundation of a historical bug knowledge base using publicly available software defect datasets.

**Data Sources:**

- Mozilla Bug Reports
- Apache Bug Reports
- Eclipse Bug Reports

---

## 🚀 Project Development – Milestone 2

**Milestone 2: Intelligent Bug Analysis Agents**

Milestone 2 focuses on developing intelligent agents that automatically analyze submitted software bugs, classify their severity and priority, examine stack traces and error logs, and generate structured diagnostic results.

### M2.1 – Triage Agent

Implemented the Triage Agent to automatically analyze and classify incoming bug reports.

**Key Features:**

- Automatic severity classification:
  - Critical
  - High
  - Medium
  - Low
- Automated priority assessment.
- Identification of potentially affected application components.
- Confidence scoring for classification results.
- Reasoning and explanations behind classification decisions.
- Structured triage results associated with submitted bug reports.

### M2.2 – Log Analysis Agent

Developed the Log Analysis Agent to examine application error logs and stack traces to identify useful debugging information.

**Key Features:**

- Stack trace parsing and analysis.
- Exception type identification.
- Error message extraction.
- Identification of failure points.
- Analysis of relevant log information.
- Identification of potentially affected classes, files, and components.
- Structured log analysis results.

### M2.3 – Multi-Agent Integration

Integrated the Triage Agent and Log Analysis Agent into the existing bug submission and diagnosis backend.

**Key Features:**

- Integrated both agents into the backend workflow.
- Automatic agent execution during bug processing.
- Shared bug information between agents.
- Structured output generation from individual agents.
- Integration of agent results with submitted bug records.
- API-based access to integrated agent functionality.

**Integrated Workflow:**

```mermaid
flowchart TD
    A["Bug Report Submission"] --> B["Backend API"]
    B --> C["Validation & Storage"]
    C --> D["Agent Execution"]
    D --> E["Triage Agent"]
    D --> F["Log Analysis Agent"]
    E --> G["Integrated Agent Results"]
    F --> G
    G --> H["Persist Agent Context"]
    H --> I["API Response"]
```

### M2.4 – Agent Validation and API Integration

Implemented validation and testing procedures to verify the functionality of individual agents and their integrated execution.

**Validation Activities:**

- Triage Agent classification validation.
- Log Analysis Agent output validation.
- Integrated execution of both agents.
- Verification of agent-generated results.
- API POST endpoint testing.
- API GET endpoint testing.
- Verification of persisted bug information and agent context.
- Interactive API testing through FastAPI Swagger documentation.

**API Documentation:**

`http://127.0.0.1:8000/docs`

**Important API Operations:**

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/bugs` | Submit bug and execute integrated processing |
| GET | `/api/bugs/{bug_id}` | Retrieve bug information and associated results |
| GET | `/api/bugs` | Retrieve submitted bug records |

### Milestone 2 Outcome

Successfully developed and integrated the Triage Agent and Log Analysis Agent into the Intelligent Bug Diagnosis Platform.

The platform now supports automated bug classification, priority assessment, affected component identification, stack trace analysis, and structured diagnostic result generation.

Both agents have been validated through backend testing and API integration.

**Milestone 2 Status: Completed**

---
---

## 🚀 Project Development – Milestone 3

**Milestone 3: Advanced Bug Diagnosis, Root Cause Analysis & Fix Recommendation**

Milestone 3 focuses on extending the existing bug analysis pipeline by implementing three additional specialized agents: Root Cause Agent, Duplicate Detection Agent, and Remediation Agent. It also integrates all five agents into a unified diagnosis workflow and develops a structured frontend report to present the analysis results.

### M3.1 – Root Cause Analysis Agent

Implemented the Root Cause Agent to investigate potential causes of software defects using submitted bug information, stack traces, and retrieved historical defect records.

**Key Features:**

- Analyzes submitted bug descriptions and technical information.
- Uses Log Analysis Agent findings to identify failure locations.
- Retrieves relevant historical defect information from the knowledge base.
- Generates potential root cause hypotheses.
- Provides reasoning and supporting evidence for each hypothesis.
- Assigns confidence scores to root cause hypotheses.
- Identifies assumptions and missing information.
- Distinguishes current bug evidence from historical evidence.

### M3.2 – Duplicate Detection Agent

Developed the Duplicate Detection Agent to identify previously submitted or historically related software defects using semantic similarity.

**Key Features:**

- Compares incoming bug reports with existing submitted bugs.
- Retrieves semantically similar historical defect records.
- Uses embedding-based similarity matching.
- Identifies likely duplicate and related issues.
- Provides similarity scores for matching bug reports.
- Displays matching bug IDs and relevant defect information.
- Provides explanations for detected matches.
- Distinguishes likely duplicates from related issues.

### M3.3 – Remediation Agent

Implemented the Remediation Agent to generate possible corrective actions based on the diagnosis results and available historical evidence.

**Key Features:**

- Uses findings from the Triage, Log Analysis, and Root Cause Agents.
- Examines relevant historical defect information.
- Generates structured fix recommendations.
- Provides implementation steps for suggested corrections.
- Includes validation and testing steps.
- Assigns confidence scores to recommendations.
- Identifies recommendation evidence types:
  - Historical Evidence
  - Best Practice
  - Agent Reasoning
- Identifies limitations and missing technical information.
- Avoids presenting unverified historical resolutions as confirmed fixes.

### M3.4 – Five-Agent Orchestration & Integration

Integrated all five specialized agents into a unified bug diagnosis pipeline.

**Integrated Agents:**

1. Triage Agent
2. Log Analysis Agent
3. Root Cause Agent
4. Duplicate Detection Agent
5. Remediation Agent

**Key Features:**

- Integrated all five agents into the bug submission workflow.
- Established information sharing between diagnosis agents.
- Passed structured agent outputs through the orchestration layer.
- Integrated historical defect retrieval with root cause analysis and duplicate detection.
- Connected diagnosis findings with remediation recommendations.
- Persisted agent results and execution statuses.
- Supported retrieval of previously submitted bug reports and their analysis results.
- Provided structured API responses containing the findings of individual agents.

**Integrated Workflow:**

```mermaid
flowchart TD
    A["Bug Report Submission"] --> B["Backend API"]
    B --> C["Validation & Storage"]
    C --> D["Multi-Agent Orchestrator"]

    D --> E["Triage Agent"]
    D --> F["Log Analysis Agent"]

    E --> G["Diagnosis Context"]
    F --> G

    G --> H["Root Cause Agent"]
    G --> I["Duplicate Detection Agent"]

    J["Historical Bug Knowledge Base"] --> H
    J --> I

    H --> K["Integrated Diagnosis Results"]
    I --> K

    K --> L["Remediation Agent"]
    L --> M["Fix Recommendations"]
    M --> N["Persisted Bug Diagnosis Report"]
```

### M3.5 – Structured Diagnosis Report & Frontend Integration

Developed a unified frontend report to display the results of the complete five-agent diagnosis pipeline.

**Key Features:**

- Integrated the diagnosis report with the React frontend.
- Displayed original bug submission information.
- Presented structured results from all five agents.
- Displayed bug category, severity, priority, and affected component.
- Presented exception details, stack trace locations, and error information.
- Displayed root cause hypotheses with reasoning and confidence scores.
- Presented duplicate and related bug matches with similarity scores.
- Displayed remediation recommendations and implementation guidance.
- Included supporting evidence and missing information.
- Displayed agent execution statuses and overall orchestration status.
- Supported structured presentation of historical defect references.
- Included confidence indicators and evidence classifications.

### M3.6 – Agent Validation and End-to-End Testing

Performed testing and validation of the additional agents and integrated diagnosis workflow.

**Validation Activities:**

- Root Cause Agent unit testing.
- Duplicate Detection Agent unit testing.
- Remediation Agent unit testing.
- Validation of structured agent outputs.
- Verification of historical evidence retrieval.
- Testing of duplicate and related issue identification.
- Verification of remediation recommendation generation.
- Testing of persisted diagnosis results through API GET requests.
- End-to-end execution of the five-agent pipeline.
- Frontend production build validation.
- Verification of the structured diagnosis report.

**Testing Results:**

- Remediation Agent tests: 6/6 passed.
- Integrated backend test suite: 21/21 passed using the configured test suite (`python -m pytest --ignore=test_gemini.py -v`).
- Frontend production build: Successful.
- Five-agent diagnosis workflow: Successfully executed.
- Structured diagnosis report: Successfully generated and displayed.

### Milestone 3 Outcome

Successfully extended the Intelligent Bug Diagnosis Platform from an initial two-agent analysis system into a five-agent intelligent diagnosis platform.

The platform now supports automated bug triage, stack trace analysis, root cause hypothesis generation, duplicate detection, and intelligent remediation recommendations.

The integrated React frontend presents the findings through a unified structured diagnosis report, including supporting evidence, confidence scores, historical references, missing information, and agent execution statuses.

**Milestone 3 Status: Completed**

**Knowledge Base Processing Pipeline:**

```mermaid
flowchart TD
    A["Historical Bug Datasets"] --> B["Data Loading"]
    B --> C["Data Cleaning"]
    C --> D["Text Extraction"]
    D --> E["Text Chunking"]
    E --> F["Embedding Generation"]
    F --> G["Vector Indexing"]
    G --> H["Historical Bug Knowledge Base"]
    H --> I["Semantic Similarity Retrieval"]
    I --> J["Similar Bug Results"]
```

**Implemented Features:**

1. Loaded historical bug records from public datasets.
2. Cleaned and preprocessed bug descriptions and related information.
3. Extracted bug descriptions, comments, and stack traces.
4. Divided historical bug information into smaller text chunks.
5. Generated semantic embeddings using Sentence Transformers.
6. Prepared the embedding-based knowledge base.
7. Implemented the foundation for retrieving semantically similar bugs.
---

## 🚀 Project Development – Milestone 4

**Milestone 4: Frontend Development, Dashboard & Reporting**

Milestone 4 focused on developing the user interface and integrating the frontend with the backend APIs to provide an interactive bug diagnosis and management experience.

### M4.1 – Frontend Application Development

Developed the frontend using React.js and Vite to provide an interface for interacting with the Intelligent Bug Diagnosis Platform.

**Key Features:**

- Developed the main application interface.
- Integrated frontend components with FastAPI backend endpoints.
- Implemented bug submission and bug listing interfaces.
- Added structured diagnosis report presentation.
- Displayed individual agent findings and execution statuses.
- Implemented frontend API communication and response handling.

### M4.2 – Authentication and Access Management

Implemented an authentication mechanism to protect application functionality.

**Key Features:**

- Password-based login functionality.
- Backend authentication API integration.
- Signed bearer access-token generation and validation.
- Protected API requests using authentication tokens.
- Session-based token handling in the frontend.
- Logout functionality and expired-session handling.

### M4.3 – Analytics and Resolution Management

Developed additional application modules to support defect analysis and resolution management.

**Key Features:**

- Implemented a defect analytics dashboard.
- Displayed bug summaries and defect-related statistics.
- Added analytics for understanding defect patterns.
- Implemented resolution submission and management functionality.
- Added developer confirmation and approval/rejection workflow.
- Maintained resolution-related audit information.
- Implemented safeguards for verified-resolution indexing.

### M4.4 – Technical Documentation and Final Demonstration

Worked on consolidating the technical documentation and preparing the application for final demonstration.

**Documentation Activities:**

- Documented the overall system architecture.
- Documented the five-agent diagnosis pipeline.
- Recorded the historical defect retrieval workflow.
- Documented frontend and backend integration.
- Prepared API and setup instructions.
- Consolidated milestone implementation and testing information.
- Prepared deployment instructions and demonstration details.

### Milestone 4 Outcome

Successfully developed the React-based application interface and integrated it with the FastAPI backend. The application supports authenticated access, bug submission and retrieval, structured diagnosis reports, defect analytics, and resolution management.

The frontend and backend were prepared for demonstration through the configured deployment setup.

**Milestone 4 Status: Completed**

---

## 🚀 Project Development – Milestone 5

**Milestone 5: Testing, Evaluation, Deployment & Final Validation**

Milestone 5 focused on validating the complete application, evaluating the historical retrieval system, testing the integrated diagnosis workflow, and preparing the project for deployment and demonstration.

### M5.1 – Backend Testing and Validation

Performed backend testing to verify the correctness and reliability of the application modules.

**Validation Activities:**

- Unit testing of individual agent modules.
- API endpoint testing.
- Bug submission and retrieval validation.
- Database persistence verification.
- Authentication and protected API testing.
- Multi-agent orchestration testing.
- Resolution workflow validation.
- Error handling and input validation checks.

**Recorded Testing Result:**

- Integrated backend test suite: 79 tests passed.
- Test command: `python -m pytest --ignore=test_gemini.py -v`
- Two warnings were recorded during the test run.

### M5.2 – Historical Retrieval Evaluation

Evaluated the semantic retrieval pipeline using selected historical bug queries.

**Evaluation Metrics:**

| Metric | Recorded Result |
|---|---:|
| Historical bug records | 100 |
| Indexed chunks | 404 |
| Recall@5 | 1.00 |
| Mean Reciprocal Rank (MRR) | 1.00 |
| Mean retrieval latency | 12.67 ms |
| Median retrieval latency | 12.49 ms |
| P95 retrieval latency | 14.70 ms |

Eight selected queries were used for the retrieval evaluation. Four unrelated queries were also tested and returned no evidence under the tested conditions.

These results represent the selected evaluation samples and should not be interpreted as general accuracy guarantees.

### M5.3 – End-to-End Integration Testing

Validated the complete bug diagnosis workflow from submission to structured diagnosis report generation.

**Validation Activities:**

- Tested bug submission through the frontend and backend.
- Verified automatic execution of all five agents.
- Checked structured agent outputs and execution statuses.
- Verified historical defect retrieval and similar bug results.
- Tested root cause hypothesis generation.
- Verified remediation recommendations and testing steps.
- Checked persistence of diagnosis results.
- Retrieved previously submitted bugs through API endpoints.
- Validated the frontend production build.

**Recorded End-to-End Results:**

| Metric | Result |
|---|---:|
| Successful synthetic API submissions | 3/3 |
| Completed orchestration workflows | 3/3 |
| Mean execution time | 36.52 seconds |
| Median execution time | 39.57 seconds |
| Maximum execution time | 60.51 seconds |

The results are based on three synthetic submissions and are not a production performance benchmark.

### M5.4 – Deployment and Demonstration

Prepared the application for online demonstration using separate frontend and backend hosting arrangements.

**Deployment Configuration:**

| Component | Technology |
|---|---|
| Frontend | React.js + Vite |
| Frontend Hosting | Vercel |
| Backend | Python + FastAPI |
| Backend Exposure | Cloudflare Quick Tunnel |
| Database | SQLite |
| API Communication | REST APIs |

**Deployment Activities:**

- Built the frontend for production.
- Deployed the frontend application to Vercel.
- Configured the backend API URL using environment variables.
- Exposed the locally running FastAPI backend through Cloudflare Quick Tunnel.
- Connected the deployed frontend with the backend API.
- Verified application access through the deployed frontend.

**Frontend Deployment:**

https://infosys-springboard-internship-three.vercel.app/

**Deployment Note:** The frontend is hosted on Vercel, while the backend runs on the developer's local machine and is exposed through a temporary Cloudflare Quick Tunnel. This is a demonstration deployment, not a permanent production backend.

### M5.5 – Security and Final Validation

Performed final checks to improve the security and reliability of the demonstration application.

**Key Activities:**

- Implemented protected backend API access.
- Used signed authentication tokens.
- Configured environment variables for sensitive credentials.
- Excluded sensitive configuration files from version control.
- Validated uploaded file types and size restrictions.
- Checked API request validation and error handling.
- Reviewed resolution approval and audit mechanisms.
- Documented deployment limitations and future improvements.

### Milestone 5 Outcome

Completed the final testing, evaluation, and demonstration preparation of the Intelligent Bug Diagnosis Platform.

The integrated application supports bug submission, historical defect retrieval, five-agent diagnosis, structured root cause analysis, duplicate detection, remediation recommendations, analytics, and resolution management.

The project was validated through backend tests, retrieval evaluation, API integration checks, end-to-end diagnosis testing, and frontend production builds.

**Milestone 5 Status: Completed**

---

## 🎯 Overall Project Completion

The Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance was developed through five milestones, progressing from the initial bug submission and historical defect knowledge base to a complete multi-agent diagnosis application.

The final system integrates React.js, FastAPI, SQLite, Sentence Transformers, FAISS, and LLM-based reasoning to support automated software bug analysis and fix recommendation assistance.

The platform combines five specialized agents with historical defect retrieval to generate structured diagnostic findings and possible remediation steps. The generated recommendations are advisory and require developer review and testing.

**Overall Project Status: Completed – Milestones 1 to 5.**

## Project Structure

The following is a representative structure of the project. Individual
files may vary as implementation evolves.

``` text
BugDiagnosisPlatform/
│
├── backend/
│   ├── main.py
│   ├── auth.py
│   ├── app_database.py
│   ├── schemas.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .dockerignore
│   │
│   ├── agents/
│   │   ├── triage_agent.py
│   │   ├── log_analysis_agent.py
│   │   ├── root_cause_agent.py
│   │   ├── duplicate_detection_agent.py
│   │   └── remediation_agent.py
│   │
│   ├── routes/
│   │   ├── bugs.py
│   │   ├── analytics.py
│   │   └── resolutions.py
│   │
│   ├── analytics/
│   │   ├── analytics_service.py
│   │   ├── clustering.py
│   │   └── schemas.py
│   │
│   ├── data/
│   │   ├── raw/
│   │   │   └── eclipse/
│   │   │       └── sample_data.csv
│   │   └── processed/
│   │       ├── bug_chunks.faiss
│   │       ├── bug_metadata.json
│   │       └── historical_bugs.db
│   │
│   ├── uploads/
│   ├── retrieval.py
│   ├── verified_retrieval.py
│   ├── chunking.py
│   └── generate_embeddings.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   ├── DiagnosisReport.jsx
│   │   ├── main.jsx
│   │   ├── styles.css
│   │   └── components/
│   │       └── analytics/
│   │           └── AnalyticsDashboard.jsx
│   ├── package.json
│   └── vite.config.js
│
├── README.md
└── .gitignore
```

------------------------------------------------------------------------

## Installation and Local Setup

### Prerequisites

-   Windows, macOS, or Linux.
-   Python 3.10 or later (the development environment used Python
    3.13.5).
-   Node.js 18 or later.
-   npm.
-   Git.
-   A Groq API key for LLM-based Root Cause and Remediation agents.

### 1. Clone the repository

``` bash
git clone https://github.com/Chevva-Bhavanica/Infosys-Springboard-Internship.git
cd Infosys-Springboard-Internship
```

If you already have the project folder, open a terminal in that folder
instead.

### 2. Set up the backend

Windows CMD:

``` cmd
cd backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the virtual environment already exists, do not recreate it; activate
it:

``` cmd
.venv\Scripts\activate
```

### 3. Set up the frontend

Open another terminal:

``` cmd
cd frontend
npm install
```

------------------------------------------------------------------------

## Configuration

Create a local environment file at:

``` text
backend/.env
```

Use `backend/.env.example` as the template when available. Configure the
variables required by the local application:

``` env
GROQ_API_KEY=replace_with_your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b

APP_LOGIN_PASSWORD=choose_a_strong_password
APP_AUTH_SECRET=replace_with_a_long_random_secret

CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

The exact environment variables depend on the enabled integrations and
current configuration. Keep `.env` private and do not commit it to
GitHub.

**Never paste real API keys, passwords, signing secrets, or access
tokens into README files, source code, screenshots, or public issue
reports.**

------------------------------------------------------------------------

## Running the Application

### Backend --- Terminal 1

From the project root:

``` cmd
cd backend
.venv\Scripts\activate
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Backend endpoints:

-   API root: `http://127.0.0.1:8000/`
-   Swagger documentation: `http://127.0.0.1:8000/docs`
-   Health check: `http://127.0.0.1:8000/api/health`

### Frontend --- Terminal 2

``` cmd
cd frontend
npm run dev
```

Open the local URL printed by Vite, normally:

``` text
http://localhost:5173
```

Keep both terminal windows running while using the local application.

------------------------------------------------------------------------

## Authentication

The application includes a password-based login flow.

-   The login endpoint validates the configured application password.
-   Successful login returns a signed bearer access token.
-   The frontend stores the active token in session storage and attaches
    it to protected API requests.
-   Protected bug, analytics, and resolution routes require
    authentication.
-   The token has a configured lifetime; users may need to sign in again
    after expiry.
-   The health endpoint remains available for service checks.

Configure `APP_LOGIN_PASSWORD` and `APP_AUTH_SECRET` in the backend
environment. Use a strong password and a long, randomly generated
signing secret.

The current login design is a shared application-password model. It
should not be represented as a full role-based identity and
authorization system.

------------------------------------------------------------------------

## API Overview

The backend exposes REST APIs under the `/api` prefix. The exact request
and response schemas are available in the running Swagger documentation
at `http://127.0.0.1:8000/docs`.

  ------------------------------------------------------------------------
  Method                   Endpoint                Purpose
  ------------------------ ----------------------- -----------------------
  `GET`                    `/api/health`           Check backend health

  `POST`                   `/api/auth/login`       Authenticate and obtain
                                                   an access token

  `POST`                   `/api/bugs`             Submit a bug report and
                                                   trigger processing

  `GET`                    `/api/bugs`             List recent submitted
                                                   bugs

  `GET`                    `/api/bugs/{bug_id}`    Retrieve a bug and its
                                                   stored diagnosis
                                                   context

  `/api/analytics/...`     Analytics routes        Retrieve defect
                                                   analytics

  `/api/resolutions/...`   Resolution routes       Manage resolution
                                                   submission and approval
                                                   workflow
  ------------------------------------------------------------------------

### Bug submission fields

The submission API supports the following report fields:

-   `title` --- required.
-   `description` --- required.
-   `severity` --- `Low`, `Medium`, `High`, or `Critical`.
-   `project_name`.
-   `programming_language`.
-   `stack_trace`.
-   `error_logs`.
-   `files` --- optional uploaded attachments.

### Upload validation

-   Maximum 5 files per submission.
-   Maximum 10 MB per file.
-   Maximum 25 MB total.
-   Supported extensions: `.txt`, `.log`, `.json`, `.csv`, `.pdf`.
-   Text files are checked for UTF-8 validity.
-   JSON files are checked for valid JSON syntax.
-   PDF uploads are checked for a PDF signature.

Use Swagger UI to inspect the complete endpoint schemas and test
authenticated API calls.

------------------------------------------------------------------------

## Testing and Evaluation

Testing was performed throughout the project milestones, including
agent-level tests, API tests, retrieval experiments, integration checks,
and frontend production builds.

### Recorded automated test result

The recorded integrated backend test command was:

``` cmd
python -m pytest --ignore=test_gemini.py -v
```

Recorded result in the project documentation:

  Metric                    Result
  ---------------- ---------------
  Passed tests                  79
  Warnings                       2
  Execution time     59.28 seconds

The warnings in that run concerned deprecated FastAPI startup-event
handling. These results describe the recorded test run and may vary with
later dependency or code changes.

### Recorded historical retrieval evaluation

Eight selected representative queries were used.

  Metric                         Recorded result
  ---------------------------- -----------------
  Recall@5                                  1.00
  Mean Reciprocal Rank (MRR)                1.00
  Mean retrieval latency                12.67 ms
  Median retrieval latency              12.49 ms
  P95 retrieval latency                 14.70 ms

All expected historical bug IDs ranked first for those selected queries.

**Evaluation limitation:** the sample contained only eight selected
queries. These results demonstrate behavior on the tested examples; they
do not establish general retrieval accuracy across arbitrary software
defects.

### Insufficient-evidence checks

Four unrelated queries were tested. All four returned zero evidence
under the tested conditions. This is a preliminary check and requires a
larger evaluation set.

### Recorded end-to-end API tests

Three synthetic bug submissions were tested through the API.

  Metric                                Recorded result
  ----------------------------------- -----------------
  Successful HTTP responses                         3/3
  Completed orchestration workflows                 3/3
  Mean execution time                     36.52 seconds
  Median execution time                   39.57 seconds
  Maximum execution time                  60.51 seconds

The sample size is small and should not be treated as a production
performance benchmark.

### Example validated diagnosis

A representative Java login bug produced the following tested findings:

-   Bug category: Functional.
-   Severity: High.
-   Priority: P1.
-   Affected component: Authentication.
-   Exception type: `NullPointerException`.
-   Failure file: `LoginService.java`.
-   Candidate failure line: 42.

This example illustrates the structured outputs of the Triage and Log
Analysis agents for the supplied test input. It does not imply that
every report will contain the same fields or confidence.

------------------------------------------------------------------------

## Deployment

### Current demonstration deployment

The current demonstration arrangement separates the frontend and
backend:

  Component                     Hosting
  ----------------------------- ---------------------------------------------
  Frontend                      Vercel
  Backend                       FastAPI running on the developer's computer
  Public backend access         Cloudflare Quick Tunnel
  Database and uploaded files   Local backend filesystem

Frontend:

https://infosys-springboard-internship-three.vercel.app/

The backend is exposed temporarily through a Cloudflare Quick Tunnel.
The tunnel URL is generated when the tunnel starts and may change
between sessions.

### Start the backend after restarting Windows

Open CMD Window 1:

``` cmd
cd C:\Users\bhava\Desktop\BugDiagnosisPlatform\backend
.venv\Scripts\activate
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Keep the window open.

### Start Cloudflare Tunnel

Open CMD Window 2:

``` cmd
cloudflared tunnel --url http://127.0.0.1:8000
```

Copy the newly generated `https://....trycloudflare.com` URL.

### Update the Vercel API URL when the tunnel changes

In Vercel:

1.  Open the project dashboard.
2.  Select **Settings → Environment Variables**.
3.  Set `VITE_API_URL` to the new tunnel URL followed by `/api`.

Example:

``` text
https://YOUR-CURRENT-TUNNEL.trycloudflare.com/api
```

4.  Save the environment variable.
5.  Redeploy the frontend.

If the tunnel URL has not changed, no environment-variable update or
redeployment is required.

### Deployment limitations

This is a demonstration setup, not a permanently hosted backend. The
developer's computer must remain powered on and connected to the
internet. The Uvicorn and Cloudflare Tunnel processes must remain
running. The Quick Tunnel URL is temporary. A production deployment
would require a persistent backend host, durable database and file
storage, secret management, monitoring, and stronger operational
controls.

------------------------------------------------------------------------

## Security and Operational Notes

-   Keep `.env` files out of version control.
-   Never commit API keys, login passwords, signing secrets, or bearer
    tokens.
-   Use HTTPS for public access.
-   Keep the backend and tunnel processes running only when the
    demonstration is intended to be available.
-   Do not upload confidential source code, production credentials,
    customer information, or sensitive logs into a public demo.
-   Uploaded files are stored on the backend filesystem in the current
    local setup.
-   Apply appropriate retention and deletion policies to uploaded
    debugging artifacts.
-   Review all generated recommendations before applying them.
-   Approval audit fields are present in the resolution workflow; the
    shared-password login should not be confused with individually
    verified approver identities or a complete role-based authorization
    system.

------------------------------------------------------------------------

## Known Limitations

1.  **Historical dataset size:** the inspected historical knowledge base
    contains 100 bug records and 404 indexed chunks. A larger and more
    diverse dataset is needed for broader coverage.
2.  **LLM availability:** Root Cause and Remediation depend on the
    configured Groq API service and valid credentials.
3.  **Diagnostic uncertainty:** generated root causes are hypotheses,
    and generated fixes are suggestions.
4.  **Similarity interpretation:** semantically similar reports can have
    different causes. Similarity scores alone cannot establish
    duplication.
5.  **Evaluation size:** retrieval and end-to-end performance
    measurements were collected from small selected samples.
6.  **Verified-resolution population:** the inspected
    verified-resolution index contained zero approved fixes; a populated
    index and subsequent retrieval should be demonstrated before
    claiming that knowledge-base growth has been validated end to end.
7.  **Authentication scope:** the current password-based login is
    suitable for a controlled demonstration but is not a complete
    multi-user identity, role, or permission system.
8.  **Deployment model:** the current backend is hosted on a local
    computer and exposed through a temporary tunnel; it is not a
    persistent production cloud service.
9.  **Agent accuracy benchmarking:** a large manually labelled
    ground-truth benchmark for root-cause and remediation accuracy has
    not been established.

------------------------------------------------------------------------

## Future Enhancements

-   Expand the historical defect knowledge base with additional
    open-source datasets.
-   Add more language-specific stack-trace parsers and diagnostic rules.
-   Populate the verified-resolution knowledge base with real
    developer-confirmed and approved fixes.
-   Demonstrate subsequent retrieval of those verified fixes.
-   Improve duplicate-detection thresholds using larger labelled
    evaluation datasets.
-   Establish a manually reviewed benchmark for root-cause and
    remediation quality.
-   Add multi-user authentication, developer/approver roles, and
    identity-backed audit trails.
-   Add automated regression-test generation and execution in a
    controlled environment.
-   Improve observability, logging, rate limiting, and error monitoring.
-   Move the backend to persistent cloud infrastructure with durable
    database and attachment storage.
-   Optimize model calls, caching, and end-to-end latency.

------------------------------------------------------------------------

## Project Information

  -----------------------------------------------------------------------------------------------------------------------------------------------------------
  Field                               Details
  ----------------------------------- -----------------------------------------------------------------------------------------------------------------------
  Project Title                       Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance

  Program                             Infosys Springboard Virtual Internship Program

  Domain                              AI, ML, NLP, RAG, and Software Engineering

  Frontend                            React, Vite, JavaScript

  Backend                             Python, FastAPI

  Database                            SQLite

  Vector Search                       FAISS

  Embedding Model                     `all-MiniLM-L6-v2`

  LLM Provider                        Groq API

  Repository                          [Chevva-Bhavanica/Infosys-Springboard-Internship](https://github.com/Chevva-Bhavanica/Infosys-Springboard-Internship)

  Live Frontend Demo                  [Open Application](https://infosys-springboard-internship-three.vercel.app/)
  -----------------------------------------------------------------------------------------------------------------------------------------------------------

------------------------------------------------------------------------

## Conclusion

The Intelligent Bug Diagnosis Platform demonstrates an integrated
approach to AI-assisted software debugging. It combines bug submission
and validation, historical defect retrieval, semantic similarity search,
five specialized diagnosis agents, structured reporting, analytics, and
a verified-resolution workflow.

The project brings multiple debugging-support activities into a single
application and provides developers with contextual evidence and
actionable investigation guidance. Its outputs are intended to
support---not replace---developer analysis, code review, and testing.

**Built as part of the Infosys Springboard Virtual Internship Program.**
