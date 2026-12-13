

\# 7. Semantic Similarity and Similarity Thresholds



\## 7.1 Introduction



The Intelligent Bug Diagnosis Platform uses semantic similarity to identify historically related software defects and detect potential duplicate bug reports.



The system uses SentenceTransformer embeddings and FAISS vector indexing to compare bug descriptions based on their semantic meaning rather than relying only on exact keyword matches.



Semantic similarity is used in two main modules:



1\. Historical Defect Retrieval.

2\. Duplicate Detection.



Although both modules use similarity-based techniques, they apply different filtering and classification rules.



\## 7.2 Embedding Generation Approach



The platform uses the SentenceTransformer model:



`all-MiniLM-L6-v2`



The model converts textual bug information into numerical vectors.



\### Embedding configuration



| Parameter | Value |

|---|---|

| Model | `all-MiniLM-L6-v2` |

| Embedding dimension | 384 |

| Data type | Float32 |

| Normalization | L2 normalization |

| Vector database | FAISS |

| Index type | `IndexFlatIP` |



The embedding process converts bug descriptions, comments, stack traces, and other relevant text into vector representations.



Because the vectors are normalized, their inner product corresponds to cosine similarity.



A higher similarity score indicates greater semantic similarity between two text representations.



\## 7.3 Historical Defect Retrieval



\*\*Implementation:\*\* `backend/retrieval.py`



Historical defect retrieval identifies previously reported bugs that may be relevant to a newly submitted issue.



\### Query construction



The search query combines available information from:



\- Bug title.

\- Project name.

\- Programming language.

\- Description.

\- Stack trace.

\- Error logs.



The query is converted into an embedding and compared against the historical FAISS index.



\### Retrieval configuration



The retrieval function is:



`find\_similar\_bugs(query, top\_k=5, context=None)`



The system considers an initial candidate set using:



`min(index.ntotal, max(50, top\_k \* 10))`



The candidate results are then filtered and ranked.



\### Filtering thresholds



| Condition | Action |

|---|---|

| Similarity below 0.45 AND technical overlap below 2 | Reject candidate |

| Comment chunk with similarity below 0.50 AND technical overlap below 3 | Reject candidate |

| Description or stack-trace chunk | Apply +0.02 ranking adjustment |



The best matching chunk for each historical bug is retained.



Results are ranked using adjusted scores and technical overlap.



\*\*Important:\*\* The 0.45 and 0.50 values are candidate filtering thresholds. They are not duplicate-classification thresholds.



\### Retrieved information



The historical retrieval module returns:



\- Historical bug ID.

\- Summary.

\- Description.

\- Project and component.

\- Severity and status.

\- Matched chunk type.

\- Matched chunk text.

\- Raw similarity score.

\- Technical overlap.

\- Adjusted ranking score.

\- Recorded resolution.



The default number of returned historical matches is five.



\## 7.4 Duplicate Detection Approach



\*\*Implementation:\*\* `backend/agents/duplicate\_detection\_agent.py`



The Duplicate Detection Agent identifies whether a newly submitted bug is likely to be a duplicate or related to an existing issue.



It uses embedding-based semantic comparison.



\### Comparison sources



The agent compares the submitted bug against:



1\. Historical defect records.

2\. Previously submitted bug reports.

3\. Available verified resolution matches.



The comparison produces similarity scores used to classify matching defects.



\### Duplicate classification thresholds



The configured thresholds are:



| Similarity Score | Classification | Interpretation |

|---|---|---|

| ≥ 0.82 | `likely\_duplicate` | Strong semantic similarity |

| ≥ 0.62 and below 0.82 | `related\_issue` | Potentially related defect |

| Below 0.62 | No match classification | Insufficient similarity for these categories |



The thresholds are configurable through:



\- `DUPLICATE\_THRESHOLD = 0.82`

\- `RELATED\_THRESHOLD = 0.62`



\### Duplicate detection outputs



The agent produces:



\- `duplicate\_status`

\- `is\_duplicate`

\- `matching\_bug\_ids`

\- `matches`

\- `analysis\_summary`

\- `agent\_version`



The results are passed to the Remediation Agent as additional diagnostic context.



\## 7.5 Difference Between Retrieval and Duplicate Detection



Historical retrieval and duplicate detection serve different purposes.



| Feature | Historical Retrieval | Duplicate Detection |

|---|---|---|

| Main objective | Find useful historical information | Identify duplicate or related bugs |

| Implementation | `retrieval.py` | `duplicate\_detection\_agent.py` |

| Search method | FAISS semantic search with filtering and ranking | Embedding-based comparison |

| Thresholds | 0.45 and 0.50 filtering conditions | 0.82 and 0.62 classification thresholds |

| Additional consideration | Technical overlap and chunk type | Duplicate classification |

| Output | Top historical defect matches | Duplicate status and matching bug IDs |



Historical retrieval is designed to find useful evidence, even when two bugs are not duplicates.



Duplicate detection applies stricter classification criteria to determine whether an existing issue is sufficiently similar to the submitted bug.



\## 7.6 Example of Similarity Classification



Consider a newly submitted bug:



\*\*Title:\*\* NullPointerException during user login.



\*\*Description:\*\* The login service throws a NullPointerException when processing user authentication.



Possible similarity outcomes:



| Similarity Score | Result |

|---|---|

| 0.88 | Likely duplicate |

| 0.74 | Related issue |

| 0.51 | No duplicate or related classification |



These values are illustrative examples of threshold behavior, not measured results from a particular bug comparison.



\## 7.7 Evaluation of Historical Similarity Retrieval



The historical retrieval pipeline was tested using eight selected representative queries.



| Metric | Observed Result |

|---|---:|

| Recall@5 | 1.00 |

| Mean Reciprocal Rank (MRR) | 1.00 |

| Mean latency | Approximately 12.67 ms |

| Median latency | Approximately 12.49 ms |

| P95 latency | Approximately 14.70 ms |



All expected historical bug IDs ranked first in the selected evaluation queries.



These results indicate successful retrieval for the tested examples. However, the evaluation dataset is small and manually selected.



The results should not be interpreted as a general guarantee of duplicate detection accuracy or performance on unseen defects.



\## 7.8 Limitations



The semantic similarity approach has some limitations:



\- Similar descriptions do not always indicate identical root causes.

\- Different wording may describe the same underlying defect.

\- Similarity scores depend on the quality of submitted descriptions and logs.

\- Incomplete stack traces may reduce retrieval quality.

\- Fixed thresholds may require adjustment for different projects and datasets.

\- Historical retrieval relevance does not prove that a historical fix is applicable to a new bug.

\- Duplicate classification has not been established through a large manually labelled benchmark.



Therefore, similarity results should be treated as diagnostic support rather than definitive proof.



\## 7.9 Conclusion



The platform uses normalized SentenceTransformer embeddings and FAISS to identify semantically similar software defects.



Historical retrieval applies filtering based on similarity and technical overlap, while Duplicate Detection uses separate thresholds of 0.82 for likely duplicates and 0.62 for related issues.



The separation of retrieval and duplicate classification allows the system to find useful historical evidence without incorrectly treating every similar defect as a duplicate.



These similarity mechanisms support root-cause investigation, duplicate identification, and evidence-based remediation recommendations.



