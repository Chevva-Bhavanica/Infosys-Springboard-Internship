#  Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance

**Infosys Springboard Virtual Internship Program**

An intelligent, AI-powered software debugging platform designed to automate bug understanding, historical defect analysis, root cause identification, and fix recommendation using Retrieval-Augmented Generation (RAG), semantic similarity, and multi-agent architecture.

---

## 📌 Project Overview

Software debugging is a time-consuming process that requires developers to manually examine bug reports, stack traces, application logs, and historical defect records.

The **Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance** aims to simplify this process by providing an intelligent system that analyzes submitted bug reports, retrieves similar historical defects, identifies potential root causes, and recommends appropriate solutions.

The platform combines Natural Language Processing (NLP), Machine Learning, Retrieval-Augmented Generation (RAG), and a multi-agent architecture to improve the efficiency and accuracy of software debugging.

### 🎯 Objectives

- Automate the initial analysis and classification of software bugs.
- Accept bug reports through direct text submission and file uploads.
- Build a historical defect knowledge base using publicly available bug datasets.
- Apply semantic similarity and vector-based retrieval to identify related bugs.
- Analyze stack traces, error logs, and bug descriptions.
- Identify potential root causes of software defects.
- Generate intelligent fix recommendations.
- Reduce manual debugging effort and improve developer productivity.

---

## 🏗️ System Architecture

The platform follows a modular, multi-agent architecture with a centralized orchestration layer and a Retrieval-Augmented Generation (RAG) knowledge base.

### High-Level Architecture

```mermaid
flowchart TD
    A["Developer / User"] --> B["Bug Submission Interface"]
    B --> C["Bug Submission API"]
    C --> D["Validation & Preprocessing"]
    D --> E["Bug Database"]

    E --> F["Multi-Agent Orchestrator"]

    F --> G["Triage Agent"]
    F --> H["Log Analysis Agent"]
    F --> I["Root Cause Agent"]
    F --> J["Duplicate Detection Agent"]
    F --> K["Remediation Agent"]

    L["Historical Bug Datasets"] --> M["Data Cleaning & Chunking"]
    M --> N["Embedding Generation"]
    N --> O["Vector Knowledge Base"]

    G --> P["Diagnosis & Analysis"]
    H --> P
    I --> P
    J --> P
    O --> J
    O --> I
    P --> K

    K --> Q["Fix Recommendations"]
    Q --> R["Developer / User"]
```

### Architecture Components

| Component | Responsibility |
|---|---|
| User Interface | Accepts bug reports and displays results |
| Bug Submission API | Handles bug submission and retrieval |
| Validation Module | Validates and processes submitted information |
| Bug Database | Stores bug reports and metadata |
| Multi-Agent Orchestrator | Coordinates the five specialized agents |
| Historical Knowledge Base | Stores historical software defect information |
| Embedding Engine | Converts textual bug information into numerical vectors |
| Retrieval Engine | Finds semantically similar historical defects |
| Diagnosis Engine | Supports root cause analysis |
| Recommendation Engine | Generates possible bug fixes |

### Five Specialized AI Agents

**1. Triage Agent**

- Examines incoming bug reports.
- Identifies bug categories and severity.
- Organizes bugs for further analysis.

**2. Log Analysis Agent**

- Examines application logs and stack traces.
- Identifies exceptions, error patterns, and relevant log information.
- Extracts useful debugging evidence.

**3. Root Cause Agent**

- Analyzes the submitted bug and retrieved historical defects.
- Identifies potential causes of the issue.
- Provides supporting diagnostic information.

**4. Duplicate Detection Agent**

- Searches the historical defect knowledge base.
- Uses semantic similarity to identify duplicate or related bug reports.
- Helps avoid repeated investigation of known issues.

**5. Remediation Agent**

- Uses diagnosis results and historical solutions.
- Generates possible corrective actions.
- Provides fix recommendations to developers.


## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core backend development |
| FastAPI | REST API development |
| Pydantic | Request validation and data schemas |
| Sentence Transformers | Semantic embedding generation |
| PyTorch | Supporting embedding model execution |
| Pandas | Historical dataset processing |
| NumPy | Numerical and vector operations |
| RAG | Historical knowledge retrieval architecture |
|React|Frontend user interface development|
|JavaScript|Frontend application logic|
|Vite|Frontend development server and production build|
| Vector Similarity Search | Identifying related historical defects |
| SQLite / Database Layer | Structured bug and knowledge-base storage, subject to configured database engine |
| Git & GitHub | Version control and project management |
| VS Code | Development environment |


### Core AI/ML Concepts

- Natural Language Processing (NLP)
- Retrieval-Augmented Generation (RAG)
- Text Chunking
- Sentence Embeddings
- Semantic Similarity
- Vector Search
- Cosine Similarity
- Multi-Agent Systems

---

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

**Current Knowledge Base Processing Results:**

| Metric | Result |
|---|---:|
| Historical bug records | 100 |
| Total generated chunks | 664 |
| Description chunks | 117 |
| Comment chunks | 381 |
| Stack trace chunks | 166 |

These results demonstrate the initial preparation of the historical defect knowledge base.

---
## 🔄 Overall System Workflow

The platform follows an integrated five-agent intelligent bug diagnosis workflow:

1. **Bug Submission:** Developer submits a bug report with relevant details, logs, stack traces, and optional attachments.
2. **Validation:** Backend validates the submitted information and uploaded files.
3. **Storage:** Bug report is stored with a unique identifier in the database.
4. **Triage Analysis:** Triage Agent classifies the bug category, severity, priority, and potentially affected component.
5. **Log Analysis:** Log Analysis Agent examines stack traces and error logs to identify exceptions, error messages, and failure locations.
6. **Root Cause Analysis:** Root Cause Agent generates potential root cause hypotheses using current bug evidence and retrieved historical defect information.
7. **Duplicate Detection:** Duplicate Detection Agent identifies likely duplicate and related bug reports using semantic similarity.
8. **Remediation:** Remediation Agent generates possible corrective actions, implementation guidance, and validation steps.
9. **Result Integration:** Findings from all five agents are integrated and persisted with the original bug report.
10. **Report Presentation:** The React frontend displays a unified structured diagnosis report containing agent findings, evidence, confidence scores, historical references, and recommendations.
11. **Bug Retrieval:** Previously submitted bug reports and their persisted diagnosis results can be retrieved using their unique bug IDs.

---

## 📁 Project Structure

```text
BugDiagnosisPlatform/
│
├── backend/
│   ├── main.py
│   ├── app_database.py
│   ├── schemas.py
│   ├── retrieval.py
│   ├── chunking.py
│   ├── generate_embeddings.py
│   │
│   ├── [Bug submission and API modules]
│   ├── [Historical dataset files]
│   ├── [Generated embedding files]
│   ├── [Database files]
│   │
│   └── requirements.txt
│
├── README.md
│
└── .gitignore
```

*The structure above highlights the main backend components; additional files and directories depend on the current implementation.*

---

## 🧪 Testing and Validation

Testing and validation are performed throughout the development of the platform.

### Milestone 1 Validation

- Backend server startup and health check.
- Bug report submission through REST APIs.
- Unique bug ID generation.
- Request validation.
- Database insertion and retrieval.
- Historical dataset processing.
- Text chunk generation.
- Embedding generation.
- Semantic similarity retrieval.

### Milestone 2 Validation

- Triage Agent severity classification.
- Priority assessment and component identification.
- Triage confidence scoring and reasoning.
- Log Analysis Agent stack trace parsing.
- Exception and error message identification.
- Failure point identification.
- Integrated execution of both agents.
- API POST request validation.
- API GET request validation.
- Verification of persisted agent context.
- FastAPI Swagger API documentation testing.

### Milestone 3 Validation

- Root Cause Agent hypothesis generation and evidence validation.
- Duplicate Detection Agent semantic similarity matching.
- Identification of likely duplicate and related issues.
- Remediation Agent recommendation generation.
- Validation of recommendation implementation and testing steps.
- Verification of historical evidence and evidence classifications.
- Five-agent orchestration and integration testing.
- Verification of persisted results through GET API requests.
- Structured diagnosis report rendering in the React frontend.
- Confidence score and agent execution status verification.
- Backend test suite execution.
- Frontend production build validation.

### API Testing

FastAPI Swagger documentation:

`http://127.0.0.1:8000/docs`

---

## 💡 Expected Impact

The platform aims to:

- Reduce manual debugging effort.
- Improve identification of previously reported defects.
- Reuse knowledge from historical software bugs.
- Accelerate root cause investigation.
- Provide context-aware fix recommendations.
- Improve software development and maintenance productivity.

---

## 👩‍💻 Project Information

**Project Title:** Intelligent Bug Diagnosis Platform with Fix Recommendation Assistance

**Program:** Infosys Springboard Virtual Internship Program

**Milestone:** Milestones 1, 2 & 3 – Foundation, Intelligent Bug Analysis, Five-Agent Diagnosis & Fix Recommendation

**Domain:** Artificial Intelligence | Machine Learning | Software Engineering | NLP | RAG

**Primary Language:** Python

**Repository:** [Add your GitHub Repository Link]

---

**Built as part of the Infosys Springboard Virtual Internship Program.**
