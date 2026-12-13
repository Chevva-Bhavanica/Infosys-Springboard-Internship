

\# 9. System Requirements, Technology Stack, APIs, and Deployment Setup



\## 9.1 Introduction



The Intelligent Bug Diagnosis Platform is a web-based application developed using React, FastAPI, SQLite, FAISS, SentenceTransformers, and Groq LLM services.



The frontend provides the bug submission interface and diagnosis report display. The backend handles validation, database operations, historical defect retrieval, agent orchestration, and remediation generation.



\## 9.2 System Requirements



\### Hardware Requirements



The following are recommended requirements for local development. They are not strict hardware limits established through benchmarking.



| Component | Recommended Requirement |

|---|---|

| Processor | Modern multi-core processor |

| RAM | 8 GB or higher |

| Storage | 5 GB or more free space |

| Internet | Required for Groq API access and model downloads |

| Display | Standard desktop display |



\### Software Requirements



| Software | Version / Configuration |

|---|---|

| Operating System | Windows 10/11 |

| Python | 3.13.5 (tested environment) |

| Node.js | 22.14.0 (tested environment) |

| Frontend | React 18 with Vite |

| Backend | FastAPI |

| Database | SQLite |

| Vector Store | FAISS |

| API Documentation | Swagger UI |

| Code Editor | Visual Studio Code |

| Browser | Modern web browser |



\## 9.3 Technology Stack



\### Frontend



| Technology | Purpose |

|---|---|

| React | User interface development |

| Vite | Frontend development server and build tool |

| JavaScript | Frontend application logic |

| CSS | Interface styling |



Important frontend files:



\- `frontend/src/App.jsx`

\- `frontend/src/api.js`

\- `frontend/src/DiagnosisReport.jsx`

\- `frontend/src/main.jsx`

\- `frontend/src/styles.css`



The Analytics Dashboard is implemented in:



`frontend/src/components/analytics/AnalyticsDashboard.jsx`



\### Backend



| Technology | Purpose |

|---|---|

| Python | Backend programming |

| FastAPI | REST API development |

| Uvicorn | ASGI application server |

| Pydantic | Data validation and structured schemas |

| SQLite | Persistent application data |

| Groq SDK | LLM API communication |



Important backend modules:



\- `backend/main.py`

\- `backend/routes/bugs.py`

\- `backend/routes/resolutions.py`

\- `backend/routes/analytics.py`

\- `backend/app\_database.py`

\- `backend/database.py`



\## 9.4 Libraries and Models



The platform uses the following major libraries and models:



| Library / Model | Purpose |

|---|---|

| SentenceTransformers | Text embedding generation |

| `all-MiniLM-L6-v2` | Semantic representation of bug information |

| FAISS | Vector similarity search |

| NumPy | Numerical vector processing |

| Groq Python SDK | Communication with Groq models |

| Pydantic | Validation of structured agent outputs |

| FastAPI | Backend API framework |

| Uvicorn | Local backend execution |



\### LLM Configuration



The Root Cause and Remediation agents use the Groq API.



The configured model is controlled through the `GROQ\_MODEL` environment variable.



Default model:



`openai/gpt-oss-120b`



The model is used for:



\- Root-cause investigation.

\- Fix recommendation generation.

\- Diagnostic explanation.

\- Validation and testing suggestions.



The Triage and Log Analysis agents use rule-based processing. Duplicate Detection uses embedding-based similarity rather than an LLM.



\## 9.5 Database Configuration



The platform uses SQLite for structured application data.



The database stores:



\- Submitted bug reports.

\- Uploaded attachment metadata.

\- Triage results.

\- Agent analysis context.

\- Resolution-related records.

\- Processing statuses.



The historical defect records are maintained separately in:



`backend/data/processed/historical\_bugs.db`



The application database is initialized through the backend database modules.



\### Database tables



| Table | Purpose |

|---|---|

| `bug\_reports` | Stores submitted defects |

| `attachments` | Stores uploaded file metadata |

| `triage\_results` | Stores triage findings |

| `agent\_contexts` | Stores combined agent analysis and execution context |



Resolution-related storage is managed through the resolution workflow.



\## 9.6 Vector Store Configuration



FAISS is used for semantic retrieval of historical defects and verified resolutions.



\### Historical Defect Index



| Parameter | Configuration |

|---|---|

| Embedding model | `all-MiniLM-L6-v2` |

| Embedding dimension | 384 |

| Vector type | Float32 |

| Normalization | L2 normalized |

| FAISS index | `IndexFlatIP` |

| Historical records | 100 |

| Historical chunks | 404 |

| Default retrieval count | 5 |



Files:



```text

backend/data/processed/

&#x20;   bug\_chunks.faiss

&#x20;   bug\_metadata.json

```



\### Verified Resolution Index



The platform maintains a separate FAISS index for approved, developer-confirmed resolutions.



Files:



```text

backend/data/processed/

&#x20;   verified\_fixes.faiss

&#x20;   verified\_fixes\_metadata.json

```



Only resolutions satisfying the approval and developer-confirmation conditions are eligible for indexing.



The inspected verified-resolution index currently contains zero records.



\## 9.7 API Documentation and Endpoints



The backend exposes REST APIs through FastAPI.



\### Main Bug APIs



| Method | Endpoint | Purpose |

|---|---|---|

| POST | `/bugs` | Submit a bug and initiate diagnosis |

| GET | `/bugs` | Retrieve submitted bug reports |

| GET | `/bugs/{bug\_id}` | Retrieve a specific bug and its analysis |



\### Bug Submission API



`POST /bugs`



The API accepts:



\- `title`

\- `project\_name`

\- `programming\_language`

\- `severity`

\- `description`

\- `stack\_trace`

\- `error\_logs`

\- `files`



The endpoint validates the submission, stores the bug, retrieves relevant evidence, and initiates the multi-agent workflow.



\### Additional API Modules



The backend also includes:



\- `backend/routes/resolutions.py` – resolution management.

\- `backend/routes/analytics.py` – defect analytics.



These modules expose resolution and analytics functionality. Their exact endpoint paths and request schemas should be taken from the current FastAPI OpenAPI documentation.



\### Swagger UI



FastAPI automatically provides interactive API documentation.



Local URL:



`http://127.0.0.1:8000/docs`



The OpenAPI schema can be accessed at:



`http://127.0.0.1:8000/openapi.json`



Swagger UI allows developers to inspect endpoints, view request schemas, and test API operations.



\## 9.8 Environment Configuration



The backend uses environment variables for external service configuration.



The Groq API configuration includes:



| Variable | Purpose |

|---|---|

| `GROQ\_API\_KEY` | Authenticates requests to the Groq API |

| `GROQ\_MODEL` | Selects the configured LLM model |



The model has a default value of `openai/gpt-oss-120b` when no alternative is configured.



API credentials must be stored securely in the local environment and must not be committed to the GitHub repository.



\## 9.9 Deployment Setup



The current implementation supports local development deployment using separate frontend and backend servers.



\### Project Structure



```text

BugDiagnosisPlatform/

|

|-- backend/

|   |-- agents/

|   |-- analytics/

|   |-- routes/

|   |-- data/

|   |-- uploads/

|   |-- main.py

|   |-- retrieval.py

|   |-- verified\_retrieval.py

|   |-- database.py

|   |

|-- frontend/

|   |-- src/

|   |-- public/

|   |-- package.json

|   |-- vite.config.js

|

|-- README.md

```



\### Step 1: Start the Backend



Open Command Prompt and navigate to:



```cmd

cd C:\\Users\\bhava\\Desktop\\BugDiagnosisPlatform\\backend

```



Activate the virtual environment:



```cmd

.venv\\Scripts\\activate

```



Start the FastAPI server:



```cmd

python -m uvicorn main:app --reload --port 8000

```



Backend URL:



`http://127.0.0.1:8000`



\### Step 2: Start the Frontend



Open a second Command Prompt window:



```cmd

cd C:\\Users\\bhava\\Desktop\\BugDiagnosisPlatform\\frontend

```



Install dependencies if required:



```cmd

npm install

```



Start the Vite development server:



```cmd

npm run dev

```



The frontend is configured to run on:



`http://localhost:5173`



\### Step 3: Access the Application



Open the frontend URL in a web browser:



`http://localhost:5173`



The backend API documentation is available at:



`http://127.0.0.1:8000/docs`



\## 9.10 Network and Upload Configuration



The backend CORS configuration allows communication with the local frontend running at:



`http://localhost:5173`



The bug submission module supports the following upload restrictions:



| Configuration | Limit |

|---|---:|

| Supported formats | TXT, LOG, JSON, CSV, PDF |

| Maximum number of files | 5 |

| Maximum individual file size | 10 MB |

| Maximum total upload size | 25 MB |



The backend also performs file-format and content validation before storing uploaded attachments.



\## 9.11 Deployment Considerations



The current setup is intended for local development and demonstration.



For production deployment, additional configuration would be required, including:



\- Production-grade application server configuration.

\- Secure secret and API-key management.

\- HTTPS and appropriate CORS restrictions.

\- User authentication and authorization.

\- Database backup and recovery.

\- Persistent file storage.

\- Logging and monitoring.

\- Resource management for embedding generation and LLM requests.



A production deployment configuration should be tested separately from the local development setup.



\## 9.12 Conclusion



The platform combines React and Vite for frontend development, FastAPI and Python for backend processing, SQLite for persistent data, FAISS for vector retrieval, SentenceTransformers for embeddings, and Groq for LLM-based diagnosis.



The application exposes REST APIs for bug submission and retrieval, with additional modules for resolution management and analytics.



The current deployment uses separate local frontend and backend servers, allowing developers to submit defects, execute the diagnosis workflow, and inspect results through the web interface and Swagger documentation.



