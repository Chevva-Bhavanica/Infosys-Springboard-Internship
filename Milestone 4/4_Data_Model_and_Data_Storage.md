

\# 4. Data Model and Data Storage



\## 4.1 Introduction



The Intelligent Bug Diagnosis Platform uses SQLite for structured application data and FAISS for vector-based semantic retrieval.



The data model organizes information into six major categories:



1\. Historical defect records.

2\. Submitted bug reports and attachments.

3\. Embeddings and vector indexes.

4\. Retrieval metadata.

5\. Agent analysis results.

6\. Confirmed resolution records.



This separation allows the platform to store bug information, retrieve relevant historical defects, coordinate agent analysis, and maintain resolution evidence.



\## 4.2 Historical Defect Data Model



Historical defects are imported from the Eclipse defect dataset.



\*\*Source file:\*\*

`backend/data/raw/eclipse/sample\_data.csv`



\*\*Processed database:\*\*

`backend/data/processed/historical\_bugs.db`



The inspected dataset contains 100 historical bug records.



The historical defect data includes the following fields:



| Field | Description |

|---|---|

| `bug\_id` | Unique historical defect identifier |

| `summary` | Short defect description |

| `description` | Detailed defect information |

| `project` | Associated software project |

| `component` | Affected software component |

| `severity` | Defect severity |

| `priority` | Defect priority, when available |

| `status` | Current or recorded defect status |

| `stack\_trace` | Technical failure information |

| `comments` | Historical discussion and investigation details |

| `resolution` | Recorded resolution information |



Some fields may be unavailable in individual historical records.



Historical defects are used as reference information during semantic retrieval and diagnosis.



\## 4.3 Submitted Bug Data Model



New bug reports submitted through the frontend are stored in the application's SQLite database.



The implementation uses the following tables:



\### A. `bug\_reports`



Stores the submitted bug information and its processing state.



The logical fields include:



| Field | Description |

|---|---|

| `bug\_id` | Unique generated bug identifier |

| `title` | Bug title |

| `project\_name` | Project associated with the bug |

| `programming\_language` | Programming language |

| `severity` | User-reported severity |

| `description` | Detailed bug description |

| `stack\_trace` | Submitted stack trace |

| `error\_logs` | Additional error information |

| `status` | Bug processing status |

| `created\_at` | Submission timestamp |



Bug identifiers follow the format `BUG-XXXXXXXX`.



\### B. `attachments`



Stores information about files uploaded with bug reports.



| Field | Description |

|---|---|

| `bug\_id` | Associated bug identifier |

| `filename` | Original filename |

| `stored filename` | Generated storage filename |

| `file type` | Attachment format |

| `file size` | File size |

| `SHA-256` | File integrity hash |



Uploaded files are stored separately in the backend uploads directory, while their metadata is maintained in SQLite.



Supported formats include TXT, LOG, JSON, CSV, and PDF.



\## 4.4 Embeddings and Vector Store Data Model



The platform converts historical defect text into numerical embeddings to support semantic similarity search.



\### Embedding generation



The SentenceTransformer model `all-MiniLM-L6-v2` is used to generate embeddings.



| Property | Configuration |

|---|---|

| Model | `all-MiniLM-L6-v2` |

| Embedding dimension | 384 |

| Data type | Float32 |

| Normalization | L2 normalized |

| Vector index | FAISS |

| Index type | `IndexFlatIP` |



Historical defect records are divided into smaller text chunks before embedding generation.



The inspected index contains 404 chunks:



| Chunk Type | Number of Chunks |

|---|---:|

| Description | 117 |

| Comments | 208 |

| Stack trace | 79 |

| \*\*Total\*\* | \*\*404\*\* |



\### Vector index files



```text

backend/data/processed/

&#x20;   bug\_chunks.faiss

&#x20;   bug\_metadata.json

```



The FAISS index stores the numerical vectors, while the JSON metadata file maintains the information required to associate retrieved vectors with their original defect records.



\## 4.5 Retrieval Metadata Model



Each historical text chunk is associated with metadata.



The metadata structure includes:



| Field | Description |

|---|---|

| `chunk\_id` | Unique identifier for the text chunk |

| `bug\_id` | Original historical bug identifier |

| `source` | Source dataset |

| `project` | Associated project |

| `component` | Affected component |

| `chunk\_type` | Description, comments, or stack trace |

| `chunk\_text` | Text represented by the embedding |



Chunk identifiers are generated using SHA-256-based identification.



During retrieval, metadata helps identify the original defect, its project, component, and matching text.



The retrieval process returns information such as:



\- Historical bug ID.

\- Summary and description.

\- Project and component.

\- Severity and status.

\- Matched chunk type and text.

\- Similarity score.

\- Technical overlap.

\- Recorded resolution.



\## 4.6 Agent Analysis Results Data Model



The platform stores agent outputs so that the diagnosis can be retrieved and displayed later.



The application database includes the following tables:



\### A. `triage\_results`



Stores structured findings produced by the Triage Agent.



Important information includes:



\- Bug category.

\- Severity.

\- Priority.

\- Affected component.

\- Confidence.

\- Reasoning.

\- Evidence.

\- Missing information.

\- Agent version.



\### B. `agent\_contexts`



Stores the combined agent analysis context and orchestration information.



It includes:



\- Agent outputs.

\- Individual agent execution statuses.

\- Agent errors, when applicable.

\- Analysis timestamp.

\- Overall orchestration status.



The orchestration status can be:



| Status | Meaning |

|---|---|

| `completed` | All agents completed successfully |

| `partial` | Some agents completed successfully |

| `failed` | All agents failed |



The combined analysis context is stored in JSON form, allowing the backend to retain structured outputs from the different agents.



\## 4.7 Confirmed Resolution Data Model



The platform includes a resolution management workflow for collecting and validating proposed defect resolutions.



Resolution information includes:



| Field | Description |

|---|---|

| `resolution\_id` | Unique resolution record identifier |

| `bug\_id` | Associated submitted bug |

| `root\_cause` | Identified underlying cause |

| `resolution` | Proposed or recorded solution |

| `confirmed\_fix` | Developer-confirmed fix information |

| `validation\_notes` | Testing and validation details |

| `developer\_name` | Developer associated with confirmation |

| `approval\_status` | Approval state |

| `developer\_confirmed` | Indicates developer confirmation |

| `approved\_by` | Recorded approver |

| `approved\_at` | Approval timestamp |



\### Resolution indexing workflow



A resolution becomes eligible for verified retrieval only when:



\- `approval\_status = 'approved'`

\- `developer\_confirmed = 1`



Eligible records are converted into embeddings and stored in a separate FAISS index.



\*\*Verified resolution index files:\*\*



```text

backend/data/processed/

&#x20;   verified\_fixes.faiss

&#x20;   verified\_fixes\_metadata.json

```



The metadata contains the resolution identifier, bug identifier, root cause, resolution, confirmed fix, validation notes, developer information, approval information, and content hash.



The verified retrieval process checks approval and developer-confirmation status before using a resolution as trusted evidence.



\*\*Current implementation status:\*\* The verified-resolution indexing workflow is implemented, but the inspected index currently contains zero approved fixes. Therefore, a populated verified-resolution knowledge base and its retrieval-based growth demonstration are not yet established.



\## 4.8 Data Relationships



The main logical relationships are:



```text

Historical Defect

&#x20;      |

&#x20;      v

Historical Text Chunks

&#x20;      |

&#x20;      v

Embeddings + Metadata

&#x20;      |

&#x20;      v

Historical FAISS Index

&#x20;      |

&#x20;      v

New Bug Diagnosis





Submitted Bug

&#x20;      |

&#x20;      +------> Attachments

&#x20;      |

&#x20;      +------> Triage Results

&#x20;      |

&#x20;      +------> Agent Context

&#x20;      |

&#x20;      +------> Resolution Records

&#x20;                      |

&#x20;                      v

&#x20;             Approval and Confirmation

&#x20;                      |

&#x20;                      v

&#x20;             Verified Resolution Index

```



A submitted bug can have multiple attachments and a combined diagnosis context containing results from multiple agents. Resolution records are associated with bugs and become eligible for verified indexing after the required confirmation and approval conditions are met.



\## 4.9 Data Storage Summary



| Data Category | Storage | Purpose |

|---|---|---|

| Historical defects | SQLite historical database | Stores imported defect records |

| Submitted bugs | Application SQLite database | Stores new bug reports |

| Attachments | File system and SQLite metadata | Stores uploaded files and their details |

| Agent results | SQLite | Stores structured analysis and execution context |

| Historical embeddings | FAISS | Semantic retrieval of historical defects |

| Historical metadata | JSON | Maps vectors to historical defect information |

| Confirmed resolutions | Resolution workflow storage | Maintains resolution and approval information |

| Verified embeddings | Separate FAISS index | Retrieves approved, developer-confirmed fixes |



\## 4.10 Conclusion



The platform uses a combination of relational storage, JSON metadata, and vector indexing to manage defect information.



SQLite maintains submitted bugs, attachments, triage findings, and agent contexts. The historical defect database provides previously recorded defect information. FAISS stores embeddings for semantic retrieval, while metadata connects retrieved vectors to their original records.



A separate verified-resolution workflow supports the collection and indexing of approved, developer-confirmed fixes.



This data model provides the foundation for historical defect retrieval, multi-agent diagnosis, structured reporting, and future knowledge-base growth.



