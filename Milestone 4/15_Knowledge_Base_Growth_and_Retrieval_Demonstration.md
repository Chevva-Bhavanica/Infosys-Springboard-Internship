

\# KNOWLEDGE BASE GROWTH AND RETRIEVAL DEMONSTRATION



\## 1. Introduction



The Intelligent Bug Diagnosis Platform includes a knowledge base growth mechanism that allows previously resolved and verified software defects to become reusable diagnostic knowledge.



When a developer resolves a submitted bug, the resolution can be recorded and submitted for approval. Once the resolution is approved and developer-confirmed, the system can generate its embedding and add it to a separate verified-resolution vector index.



When a similar bug is submitted in the future, the platform can retrieve the previously confirmed resolution and provide it as supporting evidence to the diagnosis agents.



This process helps the platform build a reusable collection of verified debugging knowledge over time.



\## 2. Objective



The objectives of this demonstration are:



1\. Submit a software bug to the platform.

2\. Process the bug through the diagnosis pipeline.

3\. Identify and implement a suitable fix.

4\. Confirm that the fix resolves the original problem.

5\. Submit the resolution to the resolution management module.

6\. Approve the resolution and mark it as developer-confirmed.

7\. Generate an embedding for the approved resolution.

8\. Add the embedding to the verified-resolution FAISS index.

9\. Submit another similar bug.

10\. Demonstrate that the previously confirmed resolution is retrieved.



The demonstration establishes the complete workflow:



\*\*Bug Submission → Diagnosis → Fix → Developer Confirmation → Approval → Indexing → Future Retrieval\*\*



\---



\## 3. Knowledge Base Architecture



The platform maintains two separate knowledge sources.



\### 3.1 Historical Defect Knowledge Base



The historical knowledge base contains previously collected software defect records.



Its main components are:



\- Historical defect dataset.

\- Preprocessing and chunking module.

\- SentenceTransformer embedding generation.

\- FAISS vector index.

\- Historical metadata.



The inspected historical knowledge base contains:



| Parameter | Value |

|---|---|

| Historical records | 100 |

| Text chunks | 404 |

| Embedding model | all-MiniLM-L6-v2 |

| Embedding dimension | 384 |

| Vector index | FAISS IndexFlatIP |



\### 3.2 Verified Resolution Knowledge Base



The verified-resolution knowledge base stores fixes that have been approved and confirmed by developers.



Its main files are:



```text

verified\_fixes.faiss

verified\_fixes\_metadata.json

```



The indexing workflow uses:



\- SentenceTransformer embeddings.

\- Normalized 384-dimensional vectors.

\- FAISS IndexFlatIP.

\- Resolution metadata.

\- Approval and developer-confirmation checks.



A resolution is eligible for indexing only when:



```text

approval\_status = 'approved'

developer\_confirmed = 1

```



The two knowledge bases remain separate so that ordinary historical defect information is not automatically treated as a verified fix.



\---



\## 4. Demonstration Scenario



For this demonstration, use a Java authentication bug.



\### Original Bug Submission



| Field | Value |

|---|---|

| Bug Title | NullPointerException during user login |

| Project | Online Banking Application |

| Programming Language | Java |

| Severity | High |

| Component | Authentication |



\*\*Description:\*\*



Users are unable to log in because the authentication service attempts to access user information when the user lookup operation returns a null value.



\*\*Stack Trace:\*\*



```text

java.lang.NullPointerException:

Cannot invoke "User.getPassword()" because "user" is null



at com.bank.auth.LoginService.authenticate(LoginService.java:42)

at com.bank.auth.AuthController.login(AuthController.java:28)

```



\### Initial Diagnosis



The platform processes the bug using its five agents.



| Agent | Illustrative Finding |

|---|---|

| Triage | Functional defect, High severity, Authentication component |

| Log Analysis | NullPointerException in LoginService.java |

| Root Cause | Possible missing null validation after user lookup |

| Duplicate Detection | Compares against historical and previous submitted bugs |

| Remediation | Recommends user lookup validation and safe error handling |



The developer reviews the diagnosis and implements an appropriate correction.



\---



\## 5. Step 1 – Implement and Verify the Fix



The developer investigates the authentication code and identifies that the user object is accessed without checking whether the lookup operation returned a valid result.



An illustrative correction is:



```java

public boolean authenticate(String username, String password) {



&#x20;   User user = userRepository.findByUsername(username);



&#x20;   if (user == null) {

&#x20;       return false;

&#x20;   }



&#x20;   return passwordEncoder.matches(

&#x20;       password,

&#x20;       user.getPassword()

&#x20;   );

}

```



This example is a possible correction for the described scenario. The actual fix must match the application's authentication design and security requirements.



\### Validation Tests



The developer performs the following tests:



| Test Case | Expected Result |

|---|---|

| Login with a valid user | Authentication succeeds |

| Login with a nonexistent user | Authentication fails safely |

| Login with an incorrect password | Authentication fails |

| Login with missing credentials | Appropriate validation error |

| Repeat login after correction | No unhandled NullPointerException |



Once the tests pass, the developer confirms that the defect is resolved.



\*\*Important:\*\* A generated remediation recommendation alone is not sufficient to mark a resolution as developer-confirmed. The actual correction must be implemented and validated.



\---



\## 6. Step 2 – Submit the Confirmed Resolution



The developer submits the resolution through the platform's resolution management functionality.



An illustrative resolution record is:



| Field | Example Value |

|---|---|

| Bug ID | Original generated bug ID |

| Root Cause | User lookup returned null and the authentication method accessed the object without validation |

| Resolution | Added null validation after user lookup |

| Confirmed Fix | Authentication now handles nonexistent users without throwing an unhandled exception |

| Validation Notes | Valid-user, nonexistent-user, and invalid-password tests passed |

| Developer Confirmation | Yes |



The resolution should also contain the actual developer and bug references required by the application.



\### Example Resolution Content



\*\*Root Cause:\*\*



The authentication service attempted to access the password property of a user object that was null.



\*\*Resolution:\*\*



Added a null check after retrieving the user record. The authentication method now handles nonexistent users safely before accessing user properties.



\*\*Confirmed Fix:\*\*



The authentication operation no longer produces an unhandled NullPointerException when the requested user does not exist.



\*\*Validation Notes:\*\*



The correction was tested using valid users, nonexistent users, and incorrect passwords. All selected tests produced the expected results.



\---



\## 7. Step 3 – Approval and Developer Confirmation



The resolution must satisfy both eligibility conditions before indexing.



```text

approval\_status = 'approved'

developer\_confirmed = 1

```



\### Resolution Approval Flow



```text

Developer Submits Resolution

&#x20;            |

&#x20;            v

&#x20;    Resolution Stored

&#x20;            |

&#x20;            v

&#x20;     Review Resolution

&#x20;            |

&#x20;      +-----+-----+

&#x20;      |           |

&#x20;      v           v

&#x20;   Approved    Rejected

&#x20;      |

&#x20;      v

Developer Confirmation

&#x20;      |

&#x20;      v

Eligibility Validation

&#x20;      |

&#x20;      v

Ready for Indexing

```



The platform should prevent unapproved or unconfirmed resolutions from entering the verified-resolution index.



\### Demonstration Evidence



Capture:



\- Resolution ID.

\- Original bug ID.

\- Submitted resolution.

\- Developer confirmation status.

\- Approval status.

\- Approval timestamp, where available.



Do not manually change the database merely to make a record appear approved during the demonstration. Use the application's actual resolution workflow.



\---



\## 8. Step 4 – Generate the Resolution Embedding



After eligibility validation, the system constructs searchable text from the resolution information.



The verified-resolution text includes:



\- Bug ID.

\- Root cause.

\- Resolution.

\- Confirmed fix.

\- Validation notes.



Illustrative combined text:



```text

Bug ID: Original bug ID



Root Cause:

User lookup returned null and the authentication

method accessed the user object without validation.



Resolution:

Added null validation after user lookup.



Confirmed Fix:

Nonexistent users are handled safely without

an unhandled NullPointerException.



Validation Notes:

Valid-user, nonexistent-user, and invalid-password

tests passed.

```



The SentenceTransformer model:



```text

all-MiniLM-L6-v2

```



generates a 384-dimensional embedding for the resolution text.



The embedding is normalized before being added to the FAISS index.



\---



\## 9. Step 5 – Add the Resolution to FAISS



The platform stores the generated embedding in the separate verified-resolution index.



\*\*Index file:\*\*



```text

verified\_fixes.faiss

```



\*\*Metadata file:\*\*



```text

verified\_fixes\_metadata.json

```



The metadata contains information such as:



| Metadata Field | Purpose |

|---|---|

| resolution\_id | Identifies the resolution |

| bug\_id | Links to the original bug |

| root\_cause | Stores the confirmed cause |

| resolution | Stores the correction |

| confirmed\_fix | Describes the verified fix |

| validation\_notes | Stores test evidence |

| developer\_name | Identifies the developer |

| approved\_by | Records the approval identity |

| approved\_at | Records approval time |

| content\_hash | Identifies the indexed content |



The indexing implementation uses temporary files and replacement operations to reduce the risk of leaving partially written index files.



It also checks index and metadata counts and clears the relevant retrieval cache after successful indexing.



\### Expected Indexing Result



Illustrative example:



```text

Verified Resolution Indexing



Resolution ID: RES-EXAMPLE

Original Bug ID: Original generated bug ID

Approval Status: approved

Developer Confirmed: 1



Embedding Generation: Successful

Vector Index Update: Successful

Metadata Update: Successful

Index and Metadata Count Check: Successful



Status: Indexed

```



The example status must be replaced with the actual result returned by the application.



\---



\## 10. Step 6 – Verify Knowledge Base Growth



After indexing, verify that the new resolution is present in both the vector index and metadata.



The following checks should be performed:



1\. Confirm that the resolution is marked as indexed.

2\. Confirm that the FAISS index contains the new vector.

3\. Confirm that the metadata contains the corresponding resolution ID.

4\. Confirm that the index and metadata counts match.

5\. Confirm that the resolution satisfies approval and developer-confirmation requirements.



\### Expected Evidence



| Check | Before Addition | After Successful Addition |

|---|---|---|

| Verified resolution records | 0 | 1 or more |

| FAISS vectors | 0 | Increased by indexed records |

| Metadata entries | 0 | Increased by indexed records |

| New resolution status | Not present | Indexed |



The values in the after column are expected outcomes for this single-resolution demonstration, not current project results.



\---



\## 11. Step 7 – Submit a Similar Bug



After the verified resolution has been indexed, submit another bug describing a similar authentication failure.



\### New Bug Submission



| Field | Value |

|---|---|

| Title | NullPointerException for nonexistent user during login |

| Project | Online Banking Application |

| Programming Language | Java |

| Severity | High |



\*\*Description:\*\*



When a user enters a username that does not exist in the system, the authentication service fails while accessing the user object returned by the user lookup operation.



The application should reject the login request safely, but instead an unhandled NullPointerException occurs.



\*\*Stack Trace:\*\*



```text

java.lang.NullPointerException:

Cannot invoke "User.getPassword()" because "user" is null



at com.bank.auth.LoginService.authenticate(LoginService.java:42)

at com.bank.auth.AuthController.login(AuthController.java:28)

```



This is a new submission with a different bug ID.



\---



\## 12. Step 8 – Retrieve the Previously Confirmed Resolution



When the new bug is submitted, the platform performs verified-resolution retrieval.



The retrieval process:



1\. Receives the new bug details.

2\. Constructs a query from the submitted bug information.

3\. Generates its embedding.

4\. Searches the verified-resolution FAISS index.

5\. Applies eligibility checks to retrieved resolution records.

6\. Returns matching verified resolutions.

7\. Supplies the retrieved evidence to the diagnosis workflow.



The retrieval implementation checks approval status, developer confirmation, and indexing status. It can also exclude the current bug from its own verified-resolution results.



\### Illustrative Retrieval Result



```json

{

&#x20; "resolution\_id": "RES-EXAMPLE",

&#x20; "bug\_id": "ORIGINAL-BUG-ID",

&#x20; "root\_cause": "User lookup returned null and the authentication method accessed the object without validation.",

&#x20; "resolution": "Added null validation after user lookup.",

&#x20; "confirmed\_fix": "Nonexistent users are handled safely without an unhandled NullPointerException.",

&#x20; "validation\_notes": "Valid-user, nonexistent-user, and invalid-password tests passed.",

&#x20; "approval\_status": "approved",

&#x20; "developer\_confirmed": true,

&#x20; "index\_status": "indexed"

}

```



This is an illustrative representation. The actual returned fields and similarity score must be taken from the live retrieval response.



\---



\## 13. Step 9 – Show How Agents Use the Retrieved Resolution



The retrieved resolution becomes verified supporting evidence for the new diagnosis.



\### Root Cause Agent



The Root Cause Agent receives:



\- New bug report.

\- Triage output.

\- Log Analysis output.

\- Historical defect matches.

\- Retrieved verified resolutions.



It can use the confirmed resolution to support its investigation of the new bug.



\### Duplicate Detection Agent



The Duplicate Detection Agent compares the new bug with available historical defects, previous submitted bugs, and verified-resolution matches.



A matching verified resolution provides useful context, but does not automatically prove that the new bug is a duplicate.



\### Remediation Agent



The Remediation Agent receives the verified resolution alongside the other diagnostic findings.



It can recommend the previously confirmed correction as supporting evidence, provided the retrieved record is valid and relevant.



The system should distinguish:



\- Verified resolution: previously approved and developer-confirmed fix.

\- Historical evidence: information from the historical defect dataset.

\- Best practice: general engineering recommendation.

\- Agent reasoning: generated explanation that requires review.



\---



\## 14. Complete Knowledge Base Growth Demonstration



```text

&#x20;      ORIGINAL BUG SUBMISSION

&#x20;                |

&#x20;                v

&#x20;         Multi-Agent Diagnosis

&#x20;                |

&#x20;                v

&#x20;      Developer Implements Fix

&#x20;                |

&#x20;                v

&#x20;       Developer Tests Fix

&#x20;                |

&#x20;                v

&#x20;      Resolution Submission

&#x20;                |

&#x20;                v

&#x20;       Approval and Confirmation

&#x20;                |

&#x20;                v

&#x20;       Eligibility Validation

&#x20;                |

&#x20;                v

&#x20;      Embedding Generation

&#x20;                |

&#x20;                v

&#x20;      Verified FAISS Index

&#x20;                |

&#x20;                v

&#x20;       Metadata Persistence

&#x20;                |

&#x20;                v

&#x20;      VERIFIED FIX AVAILABLE

&#x20;                |

&#x20;                v

&#x20;       NEW SIMILAR BUG

&#x20;                |

&#x20;                v

&#x20;      Verified Resolution Retrieval

&#x20;                |

&#x20;                v

&#x20;     Root Cause / Duplicate /

&#x20;         Remediation Agents

&#x20;                |

&#x20;                v

&#x20;       STRUCTURED DIAGNOSIS

```



\---



\## 15. Before-and-After Demonstration



| Stage | Before Resolution Addition | After Resolution Addition |

|---|---|---|

| Original bug | Diagnosed | Diagnosed and resolved |

| Confirmed fix | Not indexed | Stored as verified knowledge |

| Verified FAISS index | Empty | Contains the new embedding |

| Metadata | Empty | Contains resolution information |

| Similar future bug | No result from this resolution | Can retrieve the resolution |

| Remediation evidence | Historical evidence and agent reasoning | Can additionally include verified-resolution evidence |



The comparison should be supported by screenshots and actual index counts from the application.



\---



\## 16. Evidence to Capture During the Live Demo



Capture the following:



\### Original Bug

\- \[ ] Original bug submission.

\- \[ ] Generated bug ID.

\- \[ ] Complete diagnosis report.

\- \[ ] Developer-implemented correction.



\### Resolution Submission

\- \[ ] Resolution details.

\- \[ ] Developer confirmation.

\- \[ ] Approval status.

\- \[ ] Resolution ID.



\### Knowledge Base Indexing

\- \[ ] Embedding generation result.

\- \[ ] Successful FAISS indexing response.

\- \[ ] Updated index count.

\- \[ ] Updated metadata count.

\- \[ ] Indexed resolution status.



\### Future Retrieval

\- \[ ] New similar bug submission.

\- \[ ] New bug ID.

\- \[ ] Retrieved resolution ID.

\- \[ ] Original bug ID.

\- \[ ] Retrieved root cause and confirmed fix.

\- \[ ] Verified evidence supplied to the agents.

\- \[ ] Final diagnosis report showing the retrieved resolution.



\---



\## 17. Demonstration Success Criteria



The demonstration is successful when:



1\. A bug is submitted and diagnosed.

2\. A developer implements a correction.

3\. The correction is validated through tests.

4\. The resolution is submitted and approved.

5\. Developer confirmation is recorded.

6\. The resolution is successfully embedded and indexed.

7\. The vector index and metadata are consistent.

8\. A new similar bug is submitted.

9\. The earlier resolution is retrieved by the system.

10\. The retrieved resolution is supplied as verified evidence to the diagnosis workflow.



If any of these steps fail, record the actual failure and do not claim that knowledge-base growth has been demonstrated end to end.



\---



\## 18. Conclusion



The knowledge base growth workflow allows the Intelligent Bug Diagnosis Platform to reuse developer-confirmed debugging knowledge.



By storing approved resolutions as embeddings in a separate FAISS index, the platform can retrieve previously validated fixes when similar defects are encountered in the future.



This creates a continuous knowledge improvement cycle in which resolved defects contribute to future diagnosis and remediation.



The demonstration establishes the complete transition from a newly submitted bug to a verified resolution and its subsequent retrieval during a later diagnosis.



