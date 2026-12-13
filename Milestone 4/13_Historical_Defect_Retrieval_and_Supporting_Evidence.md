

\# HISTORICAL DEFECT RETRIEVAL AND SUPPORTING EVIDENCE



\## 1. Introduction



The Intelligent Bug Diagnosis Platform uses a Retrieval-Augmented Generation (RAG) pipeline to retrieve relevant historical defects for a newly submitted bug.



The retrieved records provide additional technical context to the Root Cause Agent, Duplicate Detection Agent, and Remediation Agent.



The platform uses the SentenceTransformer model `all-MiniLM-L6-v2` to generate 384-dimensional embeddings. FAISS performs similarity-based retrieval from the historical defect knowledge base.



The inspected historical dataset contains 100 Eclipse defect records divided into 404 text chunks.



The system retrieves up to five relevant historical results by default.



\## 2. Historical Evidence Retrieval Process



The retrieval process follows these steps:



1\. Receive the submitted bug report.

2\. Construct a search query using the title, project, programming language, description, stack trace, and error logs.

3\. Generate an embedding using `all-MiniLM-L6-v2`.

4\. Search the historical FAISS index.

5\. Apply similarity and technical-overlap filtering.

6\. Select relevant chunks and identify their associated historical defects.

7\. Return the retrieved defect information to the diagnosis workflow.

8\. Pass the retrieved evidence to the Root Cause and Remediation Agents and the duplicate comparison process.



\### Retrieval Configuration



| Parameter | Configuration |

|---|---|

| Embedding model | all-MiniLM-L6-v2 |

| Embedding dimension | 384 |

| Vector index | FAISS IndexFlatIP |

| Vector normalization | Enabled |

| Default top\_k | 5 |

| Historical records | 100 |

| Indexed chunks | 404 |

| Chunk size | 1800 characters |

| Chunk overlap | 250 characters |



\### Historical Retrieval Filtering



The current retrieval implementation applies the following conditions:



\- A candidate is rejected when similarity is below 0.45 and technical overlap is below 2.

\- Comment chunks use a stricter condition: reject when similarity is below 0.50 and technical overlap is below 3.

\- Description and stack-trace chunks receive a 0.02 ranking adjustment.

\- The best matching chunk for each historical bug is retained.



The returned `similarity\_score` is the raw FAISS score. The adjusted score is used for ranking.



These retrieval filters are different from the duplicate detection classification thresholds.



\## 3. Historical Evidence for Demonstration Bug 1



\### Bug: NullPointerException During User Login



\*\*Submitted bug details:\*\*



\- Language: Java

\- Component: Authentication

\- Exception: NullPointerException

\- Failure location: LoginService.java

\- Reported line: 42



\### Evidence to display



The retrieval system should be examined for historical defects involving:



\- NullPointerException.

\- User authentication failures.

\- Null user or user-profile objects.

\- Login-service failures.

\- Access to object properties without null validation.



\### Historical retrieval results



Record the actual results returned by the application:



| Field | Retrieved Defect 1 | Retrieved Defect 2 | Retrieved Defect 3 |

|---|---|---|---|

| Historical Bug ID | Actual ID | Actual ID | Actual ID |

| Summary | Actual summary | Actual summary | Actual summary |

| Project | Actual project | Actual project | Actual project |

| Component | Actual component | Actual component | Actual component |

| Matched chunk type | Actual type | Actual type | Actual type |

| Similarity score | Actual score | Actual score | Actual score |

| Technical overlap | Actual count | Actual count | Actual count |

| Historical resolution | Actual resolution | Actual resolution | Actual resolution |



\### Supporting evidence



Display the matched historical chunk text, especially evidence related to:



\- The exception type.

\- The affected authentication operation.

\- The failure method or component.

\- The historical resolution, if available.



\*\*Agent usage:\*\*



\- Root Cause Agent: Uses the retrieved records as historical context when investigating the null-reference problem.

\- Duplicate Detection Agent: Compares the submitted bug with similar historical defects.

\- Remediation Agent: Uses relevant historical resolutions as supporting evidence where available.



\## 4. Historical Evidence for Demonstration Bug 2



\### Bug: KeyError During Payment Processing



\*\*Submitted bug details:\*\*



\- Language: Python

\- Component: API / Backend

\- Exception: KeyError

\- Failure location: payment/api.py

\- Reported line: 58



\### Evidence to display



Examine historical defects involving:



\- Missing dictionary keys.

\- Invalid or incomplete API requests.

\- Payment-processing failures.

\- Request validation errors.

\- Missing transaction information.



\### Historical retrieval results



| Field | Retrieved Defect 1 | Retrieved Defect 2 | Retrieved Defect 3 |

|---|---|---|---|

| Historical Bug ID | Actual ID | Actual ID | Actual ID |

| Summary | Actual summary | Actual summary | Actual summary |

| Project | Actual project | Actual project | Actual project |

| Component | Actual component | Actual component | Actual component |

| Matched chunk type | Actual type | Actual type | Actual type |

| Similarity score | Actual score | Actual score | Actual score |

| Technical overlap | Actual count | Actual count | Actual count |

| Historical resolution | Actual resolution | Actual resolution | Actual resolution |



\### Supporting evidence



Show retrieved text relating to:



\- Missing request fields.

\- Dictionary or object key access.

\- API validation.

\- Payment request processing.

\- Previous fixes involving request validation.



\*\*Agent usage:\*\*



The Root Cause Agent can use relevant historical evidence to investigate missing-field handling. The Duplicate Detection Agent compares the bug with previous defects, while the Remediation Agent can use supported historical fixes to guide its recommendations.



\## 5. Historical Evidence for Demonstration Bug 3



\### Bug: TypeError in Frontend Dashboard



\*\*Submitted bug details:\*\*



\- Language: JavaScript

\- Component: Frontend / UI

\- Exception: TypeError

\- Failure location: UserProfile.jsx

\- Reported line: 24



\### Evidence to display



Examine historical defects involving:



\- JavaScript TypeError.

\- Undefined or null objects.

\- Frontend rendering failures.

\- Asynchronous data loading.

\- User-profile components.

\- Incorrect API response handling.



\### Historical retrieval results



| Field | Retrieved Defect 1 | Retrieved Defect 2 | Retrieved Defect 3 |

|---|---|---|---|

| Historical Bug ID | Actual ID | Actual ID | Actual ID |

| Summary | Actual summary | Actual summary | Actual summary |

| Project | Actual project | Actual project | Actual project |

| Component | Actual component | Actual component | Actual component |

| Matched chunk type | Actual type | Actual type | Actual type |

| Similarity score | Actual score | Actual score | Actual score |

| Technical overlap | Actual count | Actual count | Actual count |

| Historical resolution | Actual resolution | Actual resolution | Actual resolution |



\### Supporting evidence



Show retrieved historical text related to:



\- Undefined object access.

\- Missing frontend data.

\- Component rendering failures.

\- Incorrect response structures.

\- Safe property access and loading-state handling.



\*\*Agent usage:\*\*



The Root Cause Agent uses the retrieved evidence to investigate possible frontend data-handling problems. The Duplicate Detection Agent identifies potentially related defects, and the Remediation Agent can use relevant historical fixes to support its recommendations.



\## 6. Historical Evidence for Demonstration Bug 4



\### Bug: Database Connection Timeout



\*\*Submitted bug details:\*\*



\- Language: Python

\- Component: Database

\- Exception: TimeoutError

\- Failure location: database/connection.py

\- Reported line: 28



\### Evidence to display



Examine historical defects involving:



\- Database connection failures.

\- Connection timeouts.

\- Connection pool exhaustion.

\- Slow database queries.

\- Network or database availability problems.



\### Historical retrieval results



| Field | Retrieved Defect 1 | Retrieved Defect 2 | Retrieved Defect 3 |

|---|---|---|---|

| Historical Bug ID | Actual ID | Actual ID | Actual ID |

| Summary | Actual summary | Actual summary | Actual summary |

| Project | Actual project | Actual project | Actual project |

| Component | Actual component | Actual component | Actual component |

| Matched chunk type | Actual type | Actual type | Actual type |

| Similarity score | Actual score | Actual score | Actual score |

| Technical overlap | Actual count | Actual count | Actual count |

| Historical resolution | Actual resolution | Actual resolution | Actual resolution |



\### Supporting evidence



Display retrieved text related to:



\- Database connectivity.

\- Timeout exceptions.

\- Connection management.

\- Database resource usage.

\- Previous connection or query-related resolutions.



\*\*Agent usage:\*\*



The Root Cause Agent uses the retrieved records to investigate possible connectivity or resource-management problems. The Duplicate Detection Agent compares the issue with historical database defects. The Remediation Agent can use relevant historical resolutions to suggest investigation and corrective steps.



\## 7. Historical Evidence for Demonstration Bug 5



\### Bug: FileNotFoundException During Report Generation



\*\*Submitted bug details:\*\*



\- Language: Java

\- Component: File / Storage

\- Exception: FileNotFoundException

\- Failure location: ReportService.java

\- Reported line: 67



\### Evidence to display



Examine historical defects involving:



\- FileNotFoundException.

\- Missing input files.

\- Invalid file paths.

\- File permissions.

\- Report-generation failures.

\- File and storage handling.



\### Historical retrieval results



| Field | Retrieved Defect 1 | Retrieved Defect 2 | Retrieved Defect 3 |

|---|---|---|---|

| Historical Bug ID | Actual ID | Actual ID | Actual ID |

| Summary | Actual summary | Actual summary | Actual summary |

| Project | Actual project | Actual project | Actual project |

| Component | Actual component | Actual component | Actual component |

| Matched chunk type | Actual type | Actual type | Actual type |

| Similarity score | Actual score | Actual score | Actual score |

| Technical overlap | Actual count | Actual count | Actual count |

| Historical resolution | Actual resolution | Actual resolution | Actual resolution |



\### Supporting evidence



Display retrieved text related to:



\- Missing files.

\- File path configuration.

\- File access permissions.

\- Report-generation failures.

\- Previous file-handling fixes.



\*\*Agent usage:\*\*



The Root Cause Agent uses historical information to investigate possible file availability or path problems. The Duplicate Detection Agent compares the submitted report with previous file-related defects. The Remediation Agent uses relevant historical evidence to support its proposed corrective actions.



\## 8. Supporting Evidence Used by Each Agent



| Agent | Evidence Used |

|---|---|

| Triage Agent | Submitted title, description, project, programming language, and reported severity |

| Log Analysis Agent | Submitted stack trace and error logs |

| Root Cause Agent | Bug report, triage output, log-analysis output, historical defect matches, and verified resolutions |

| Duplicate Detection Agent | Submitted bug, historical defects, previous submitted bugs, and available verified-resolution matches |

| Remediation Agent | Bug details, triage, log analysis, root-cause findings, duplicate findings, historical evidence, and verified evidence |



Triage and Log Analysis are rule-based agents. Historical retrieval is used downstream to provide additional context rather than as an input to these two initial agents.



\## 9. Evidence Display Format



For each demonstration bug, the final diagnosis page or demonstration record should include:



\### A. Submitted Bug



\- Bug ID.

\- Bug title.

\- Programming language.

\- Severity.

\- Description.

\- Stack trace.



\### B. Retrieved Historical Defects



For every retrieved defect, display:



\- Historical bug ID.

\- Summary.

\- Project and component.

\- Matched chunk type.

\- Similarity score.

\- Technical overlap count.

\- Matched historical text.

\- Historical resolution, if available.



\### C. Supporting Evidence



Clearly distinguish:



1\. \*\*Current bug evidence:\*\* Information from the submitted report and its logs.

2\. \*\*Historical evidence:\*\* Relevant information retrieved from the historical defect knowledge base.

3\. \*\*Verified resolution evidence:\*\* Approved and developer-confirmed fixes retrieved from the separate verified-resolution knowledge base.

4\. \*\*Agent reasoning:\*\* Explanations generated by the diagnosis agents.



Historical similarity must not be presented as proof that two bugs have the same root cause.



\## 10. Verified Resolution Evidence



The platform maintains a separate verified-resolution index:



\- `verified\_fixes.faiss`

\- `verified\_fixes\_metadata.json`



Only resolutions satisfying the following conditions are eligible:



```text

approval\_status = 'approved'

developer\_confirmed = 1

```



The inspected verified-resolution index currently contains zero approved fixes.



Therefore, for the present demonstration:



\- Display verified-resolution retrieval as empty when no eligible records are found.

\- Do not label ordinary historical defects as verified fixes.

\- Do not claim that a developer-confirmed resolution was retrieved unless the live system actually returns one.



\## 11. Evaluation of Historical Evidence



The historical retrieval evaluation used eight selected representative queries.



| Metric | Observed Result |

|---|---:|

| Recall@5 | 1.00 |

| Mean Reciprocal Rank | 1.00 |

| Mean retrieval latency | 12.67 ms |

| Median retrieval latency | 12.49 ms |

| P95 retrieval latency | 14.70 ms |



These measurements apply to the selected retrieval evaluation queries, not automatically to all five demonstration bugs.



The five live demonstration cases should be evaluated separately by recording their actual retrieved results.



\## 12. Final Evidence Collection Checklist



\- \[ ] Submit all five demonstration bugs.

\- \[ ] Record each generated bug ID.

\- \[ ] Capture the actual historical retrieval results for each bug.

\- \[ ] Record historical bug IDs and summaries.

\- \[ ] Record similarity scores and technical overlap counts.

\- \[ ] Capture the matched chunk text.

\- \[ ] Display historical resolutions where available.

\- \[ ] Show how Root Cause uses historical context.

\- \[ ] Show how Duplicate Detection uses historical comparisons.

\- \[ ] Show how Remediation uses historical evidence.

\- \[ ] Distinguish historical records from verified resolutions.

\- \[ ] Record cases where no relevant historical defect is retrieved.



\## 13. Conclusion



Historical defect retrieval provides important context for the platform's multi-agent diagnosis process.



By retrieving related defects and displaying their matched text, similarity scores, and historical resolutions, the platform helps developers understand the evidence behind generated root-cause explanations and remediation recommendations.



The five demonstration cases provide an opportunity to show how the same retrieval pipeline supports different types of software defects.



The final presentation should use actual live retrieval results and clearly distinguish historical evidence, verified resolutions, and agent-generated reasoning.



