

\# 5. Retrieval-Augmented Generation (RAG) Pipeline



\## 5.1 Introduction



The Intelligent Bug Diagnosis Platform uses Retrieval-Augmented Generation (RAG) to provide historical defect information as supporting context during bug diagnosis.



Instead of relying only on the submitted bug description, the system retrieves relevant historical defects using semantic similarity search.



The RAG pipeline consists of the following stages:



1\. Document ingestion.

2\. Data preprocessing.

3\. Text chunking.

4\. Embedding generation.

5\. Vector indexing.

6\. Similarity-based retrieval.

7\. Context construction.

8\. Integration with diagnosis agents.



\## 5.2 Document Ingestion



The historical defect dataset used by the platform is based on Eclipse bug records.



\*\*Source dataset:\*\*



`backend/data/raw/eclipse/sample\_data.csv`



The inspected dataset contains 100 historical bug records.



The ingestion process reads the historical defect information and prepares it for further processing.



Relevant information includes:



\- Bug ID.

\- Summary.

\- Description.

\- Project.

\- Component.

\- Severity.

\- Status.

\- Comments.

\- Stack traces.

\- Resolution information.



The processed historical records are maintained in:



`backend/data/processed/historical\_bugs.db`



\## 5.3 Data Preprocessing



Preprocessing prepares the historical defect information for embedding generation.



The platform extracts relevant text fields and organizes them into meaningful sections.



The main text categories are:



\- Description.

\- Comments.

\- Stack traces.



The preprocessing stage also maintains the relationship between the extracted text and its original historical bug record.



This allows retrieved text chunks to be traced back to their source defects.



\## 5.4 Text Chunking



Large historical defect records are divided into smaller text segments called chunks.



Chunking improves retrieval by allowing the system to identify relevant portions of a defect record rather than comparing only entire documents.



The implementation is available in:



`backend/chunking.py`



\### Chunking configuration



| Parameter | Value |

|---|---:|

| Chunk size | 1800 characters |

| Chunk overlap | 250 characters |

| Historical records | 100 |

| Final chunks | 404 |



\### Chunk distribution



| Chunk Type | Count |

|---|---:|

| Description | 117 |

| Comments | 208 |

| Stack trace | 79 |

| \*\*Total\*\* | \*\*404\*\* |



The overlap preserves some surrounding context between consecutive chunks.



Each chunk receives a SHA-256-based identifier and retains metadata connecting it to the original bug.



\## 5.5 Embedding Generation



After chunking, each text segment is converted into a numerical vector called an embedding.



The platform uses the SentenceTransformer model:



`all-MiniLM-L6-v2`



\### Embedding configuration



| Parameter | Value |

|---|---|

| Model | `all-MiniLM-L6-v2` |

| Embedding dimension | 384 |

| Data type | Float32 |

| Batch size | 32 |

| Normalization | L2 normalization |



The embedding model represents the semantic meaning of the historical text as a 384-dimensional vector.



Similar bug descriptions and technical information are expected to produce embeddings that are close in vector space.



The embedding generation implementation is available in:



`backend/generate\_embeddings.py`



\## 5.6 Vector Indexing



The generated embeddings are stored in a FAISS vector index.



The platform uses:



`IndexFlatIP`



This index performs exact inner-product similarity search.



Because the embeddings are L2 normalized, inner-product scores correspond to cosine similarity.



\### Stored artifacts



```text

backend/data/processed/

&#x20;   bug\_chunks.faiss

&#x20;   bug\_metadata.json

```



\- `bug\_chunks.faiss` stores the historical defect vectors.

\- `bug\_metadata.json` stores the corresponding chunk information.



Metadata includes:



\- Chunk ID.

\- Historical bug ID.

\- Source.

\- Project.

\- Component.

\- Chunk type.

\- Chunk text.



The vector index and metadata file work together to identify the original historical defect associated with a retrieved vector.



\## 5.7 Similarity-Based Retrieval



When a new bug is submitted, the backend constructs a search query using the available bug information.



The query can include:



\- Title.

\- Project name.

\- Programming language.

\- Description.

\- Stack trace.

\- Error logs.



The query is converted into an embedding and compared against the historical FAISS index.



\*\*Implementation:\*\* `backend/retrieval.py`



\### Retrieval configuration



The retrieval function is:



`find\_similar\_bugs(query, top\_k=5, context=None)`



The system initially considers a candidate set based on the index size and requested result count.



The candidate count is calculated as:



`min(index.ntotal, max(50, top\_k \* 10))`



The retrieval implementation also applies technical-overlap filtering and ranking adjustments.



\### Filtering rules



\- A candidate is rejected when similarity is below 0.45 and technical overlap is below 2.

\- Comment chunks use a stricter rule: they are rejected when technical overlap is below 3 and similarity is below 0.50.

\- Description and stack-trace chunks receive a ranking adjustment of +0.02.



The best matching chunk for each historical bug is retained, and the results are sorted using adjusted ranking scores and technical overlap.



The API returns the raw `similarity\_score`; the adjusted score is used for ranking.



\### Retrieved information



Each result can include:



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

\- Adjusted score.

\- Resolution.



The default retrieval configuration returns up to five historical bug matches.



\## 5.8 Context Construction



Retrieved historical information is supplied to the diagnosis agents as supporting context.



The Root Cause Agent receives the top three historical matches, together with:



\- Original bug report.

\- Triage Agent findings.

\- Log Analysis Agent findings.

\- Retrieved verified resolutions, when available.



This allows the agent to compare the current defect with previously reported issues.



The Remediation Agent receives the historical evidence along with the outputs of the earlier agents.



It uses this information to generate potential fixes and validation recommendations.



The system distinguishes historical evidence from verified resolution evidence. A similar historical bug is not automatically treated as proof that its recorded resolution will fix the newly submitted defect.



\## 5.9 Verified Resolution Retrieval



The platform also maintains a separate retrieval pipeline for confirmed fixes.



\*\*Implementation:\*\* `backend/verified\_retrieval.py`



Its vector index files are:



```text

backend/data/processed/

&#x20;   verified\_fixes.faiss

&#x20;   verified\_fixes\_metadata.json

```



Only records satisfying both conditions are eligible for indexing:



\- `approval\_status = 'approved'`

\- `developer\_confirmed = 1`



The embedding text is constructed from fields such as bug ID, root cause, resolution, confirmed fix, and validation notes.



This creates a separate source of trusted resolution evidence.



\*\*Current status:\*\* The verified-resolution indexing and retrieval implementation exists, but the inspected verified index contains zero approved fixes. Therefore, the platform's current historical retrieval pipeline is populated, while the verified-fix retrieval pipeline has no indexed records in the inspected state.



\## 5.10 Complete RAG Workflow



```text

&#x20;      Eclipse Historical Dataset

&#x20;                 |

&#x20;                 v

&#x20;         Document Ingestion

&#x20;                 |

&#x20;                 v

&#x20;          Data Preprocessing

&#x20;                 |

&#x20;                 v

&#x20;            Text Chunking

&#x20;                 |

&#x20;                 v

&#x20;         Embedding Generation

&#x20;         all-MiniLM-L6-v2

&#x20;                 |

&#x20;                 v

&#x20;           FAISS Indexing

&#x20;                 |

&#x20;                 v

&#x20;       Historical Vector Store

&#x20;                 |

&#x20;                 |

&#x20;      New Bug Submitted

&#x20;                 |

&#x20;                 v

&#x20;         Query Construction

&#x20;                 |

&#x20;                 v

&#x20;         Query Embedding

&#x20;                 |

&#x20;                 v

&#x20;       Similarity Retrieval

&#x20;                 |

&#x20;                 v

&#x20;      Filtering and Ranking

&#x20;                 |

&#x20;                 v

&#x20;       Top Historical Matches

&#x20;                 |

&#x20;                 v

&#x20;         Context Construction

&#x20;                 |

&#x20;                 v

&#x20;         Root Cause Agent

&#x20;                 |

&#x20;                 v

&#x20;         Remediation Agent

&#x20;                 |

&#x20;                 v

&#x20;       Structured Diagnosis

```



\## 5.11 Evaluation of the RAG Pipeline



The historical retrieval pipeline was evaluated using eight selected representative queries.



| Evaluation Metric | Observed Result |

|---|---:|

| Recall@5 | 1.00 |

| Mean Reciprocal Rank (MRR) | 1.00 |

| Mean retrieval latency | Approximately 12.67 ms |

| Median retrieval latency | Approximately 12.49 ms |

| P95 retrieval latency | Approximately 14.70 ms |



All expected historical bug IDs ranked first in the selected evaluation queries.



These results demonstrate successful retrieval for the tested examples. However, the evaluation set is small and manually selected, so the results should not be interpreted as a general accuracy guarantee.



\## 5.12 Conclusion



The RAG pipeline connects historical software defect information with the platform's multi-agent diagnosis system.



Historical records are ingested, preprocessed, divided into chunks, converted into embeddings, and stored in a FAISS index. When a new bug is submitted, its information is converted into a query embedding and compared with historical vectors.



Relevant defect records are retrieved, filtered, ranked, and passed to the Root Cause and Remediation agents as supporting context.



This approach helps the platform use previously recorded defect information to support more informed diagnosis and fix recommendations.



