

\# FINAL DEMONSTRATION – FIVE BUG SUBMISSIONS



\## 1. Java – NullPointerException in User Authentication



\*\*Scenario:\*\* A user cannot log in because the authentication service encounters a NullPointerException while accessing user details.



\*\*Test objective:\*\* Demonstrate Java exception detection, authentication component identification, and root-cause analysis.



| Field | Value |

|---|---|

| Title | NullPointerException during user login |

| Project Name | Online Banking Application |

| Programming Language | Java |

| Severity | High |



\*\*Description:\*\*



Users are unable to log in to the application. When a user submits valid login credentials, the authentication service throws a NullPointerException while accessing the user profile.



The issue occurs during the login process and prevents users from accessing their accounts.



\*\*Stack Trace:\*\*



```text

java.lang.NullPointerException:

Cannot invoke "User.getPassword()" because "user" is null

&#x20;   at com.bank.auth.LoginService.authenticate(LoginService.java:42)

&#x20;   at com.bank.auth.AuthController.login(AuthController.java:28)

&#x20;   at com.bank.api.RequestHandler.handle(RequestHandler.java:65)

```



\*\*Error Logs:\*\*



```text

2026-12-13 10:15:21 ERROR AuthenticationService

Login request received for user: test\_user



2026-12-13 10:15:21 ERROR AuthenticationService

User lookup returned null



2026-12-13 10:15:21 ERROR LoginService

NullPointerException during authentication



2026-12-13 10:15:21 ERROR AuthController

Login request failed with HTTP 500

```



\*\*Expected demonstration:\*\*

\- Exception: NullPointerException.

\- Probable component: Authentication.

\- Severity: High.

\- Show the identified failure file and line number.

\- Display historical matches and remediation suggestions if available.



\---



\## 2. Python – KeyError in Payment API



\*\*Scenario:\*\* The payment API fails when processing a transaction because a required field is missing from the request data.



\*\*Test objective:\*\* Demonstrate Python exception parsing, API/backend component identification, and missing-information analysis.



| Field | Value |

|---|---|

| Title | KeyError while processing payment request |

| Project Name | E-Commerce Payment System |

| Programming Language | Python |

| Severity | Critical |



\*\*Description:\*\*



The payment service fails when customers attempt to complete an order. The application expects a transaction\_id field in the payment request, but the field is missing in some incoming requests.



The application raises a KeyError instead of handling the missing field gracefully. As a result, the payment operation fails.



\*\*Stack Trace:\*\*



```text

Traceback (most recent call last):

&#x20; File "payment/api.py", line 58, in process\_payment

&#x20;   transaction\_id = request\_data\["transaction\_id"]

KeyError: 'transaction\_id'

```



\*\*Error Logs:\*\*



```text

2026-12-13 10:20:10 INFO PaymentAPI

Payment request received



2026-12-13 10:20:10 INFO PaymentAPI

Validating transaction details



2026-12-13 10:20:10 ERROR PaymentService

Required field transaction\_id is missing



2026-12-13 10:20:10 ERROR PaymentAPI

Payment processing failed

```



\*\*Expected demonstration:\*\*

\- Exception: KeyError.

\- Failure file: payment/api.py.

\- Failure line: 58.

\- Probable component: API / Backend.

\- Show possible validation and error-handling recommendations.



\---



\## 3. JavaScript – TypeError in Frontend Dashboard



\*\*Scenario:\*\* The dashboard crashes because the frontend attempts to access a property of an undefined object.



\*\*Test objective:\*\* Demonstrate JavaScript error parsing and frontend/UI issue classification.



| Field | Value |

|---|---|

| Title | TypeError while loading dashboard user profile |

| Project Name | Employee Management Portal |

| Programming Language | JavaScript |

| Severity | Medium |



\*\*Description:\*\*



When employees open the dashboard, the application sometimes fails to display the user profile section.



The frontend attempts to access the name property of a user object before the user information has been loaded successfully. This results in a TypeError and interrupts dashboard rendering.



\*\*Stack Trace:\*\*



```text

TypeError: Cannot read properties of undefined (reading 'name')

&#x20;   at UserProfile (src/components/UserProfile.jsx:24:32)

&#x20;   at renderWithHooks (node\_modules/react-dom/cjs/react-dom.development.js:16305:18)

&#x20;   at updateFunctionComponent (node\_modules/react-dom/cjs/react-dom.development.js:19588:20)

&#x20;   at beginWork (node\_modules/react-dom/cjs/react-dom.development.js:21601:16)

```



\*\*Error Logs:\*\*



```text

2026-12-13 10:30:05 INFO Dashboard

Dashboard initialization started



2026-12-13 10:30:05 INFO UserProfile

Fetching user profile



2026-12-13 10:30:06 ERROR UserProfile

User profile data is unavailable



2026-12-13 10:30:06 ERROR Dashboard

TypeError occurred during profile rendering

```



\*\*Expected demonstration:\*\*

\- Exception: TypeError.

\- Failure file: UserProfile.jsx.

\- Failure line: 24.

\- Probable component: Frontend / UI.

\- Show recommendations involving data validation and safe property access.



\---



\## 4. Python – Database Connection Timeout



\*\*Scenario:\*\* The application cannot retrieve customer records because the database connection times out.



\*\*Test objective:\*\* Demonstrate database-related defect analysis and performance-related classification.



| Field | Value |

|---|---|

| Title | Database connection timeout while retrieving customer records |

| Project Name | Customer Management System |

| Programming Language | Python |

| Severity | High |



\*\*Description:\*\*



Users experience delays when opening the customer records page. The backend attempts to retrieve customer information, but the database connection exceeds the configured timeout period.



The request fails, and the application returns an internal server error.



\*\*Stack Trace:\*\*



```text

Traceback (most recent call last):

&#x20; File "customer/service.py", line 75, in get\_customers

&#x20;   result = database.execute(query)

&#x20; File "database/connection.py", line 41, in execute

&#x20;   connection = get\_connection()

&#x20; File "database/connection.py", line 28, in get\_connection

&#x20;   raise TimeoutError("Database connection timed out")



TimeoutError: Database connection timed out

```



\*\*Error Logs:\*\*



```text

2026-12-13 10:40:01 INFO CustomerService

Customer records request received



2026-12-13 10:40:01 INFO Database

Attempting database connection



2026-12-13 10:40:31 ERROR Database

Connection timeout after 30 seconds



2026-12-13 10:40:31 ERROR CustomerService

Unable to retrieve customer records

```



\*\*Expected demonstration:\*\*

\- Exception: TimeoutError.

\- Failure file: customer/service.py or database/connection.py, depending on the first parsed frame.

\- Probable component: Database.

\- Show possible connection pooling, timeout configuration, and database availability recommendations.



\---



\## 5. Java – FileNotFoundException in Report Generation



\*\*Scenario:\*\* The reporting module fails because a required input file cannot be found.



\*\*Test objective:\*\* Demonstrate file/storage error detection and analysis of a different Java exception.



| Field | Value |

|---|---|

| Title | FileNotFoundException during monthly report generation |

| Project Name | Business Analytics Application |

| Programming Language | Java |

| Severity | Medium |



\*\*Description:\*\*



The application fails to generate monthly business reports. The report-generation service attempts to read a required input file from the configured report directory, but the file is unavailable.



The exception is not handled properly, causing the report-generation operation to fail.



\*\*Stack Trace:\*\*



```text

java.io.FileNotFoundException:

reports/monthly\_sales.csv (The system cannot find the file specified)



&#x20;   at java.io.FileInputStream.open0(Native Method)

&#x20;   at java.io.FileInputStream.open(FileInputStream.java:216)

&#x20;   at java.io.FileInputStream.<init>(FileInputStream.java:157)

&#x20;   at com.analytics.ReportService.generateReport(ReportService.java:67)

&#x20;   at com.analytics.ReportController.downloadReport(ReportController.java:35)

```



\*\*Error Logs:\*\*



```text

2026-12-13 10:50:00 INFO ReportService

Monthly report generation started



2026-12-13 10:50:01 INFO ReportService

Reading reports/monthly\_sales.csv



2026-12-13 10:50:01 ERROR ReportService

Input file not found



2026-12-13 10:50:01 ERROR ReportController

Report generation failed

```



\*\*Expected demonstration:\*\*

\- Exception: FileNotFoundException.

\- Failure file: ReportService.java.

\- Failure line: 67.

\- Probable component: File / Storage.

\- Show possible file-path validation, file availability checks, and exception-handling recommendations.



\---



\## 6. Demonstration Execution Procedure



Run the frontend and backend in separate CMD windows.



\*\*Backend:\*\*



```cmd

cd C:\\Users\\bhava\\Desktop\\BugDiagnosisPlatform\\backend

.venv\\Scripts\\activate

python -m uvicorn main:app --reload --port 8000

```



\*\*Frontend:\*\*



```cmd

cd C:\\Users\\bhava\\Desktop\\BugDiagnosisPlatform\\frontend

npm run dev

```



Open the frontend at:



```text

http://localhost:5173

```



\### Steps for each bug



1\. Open the bug submission page.

2\. Enter the title, project name, programming language, and severity.

3\. Paste the description.

4\. Paste the stack trace.

5\. Paste the error logs.

6\. Submit the bug.

7\. Note the generated bug ID.

8\. Wait for the agent orchestration to finish.

9\. Open the diagnosis report.

10\. Review triage, log analysis, historical matches, root-cause findings, duplicate detection, and remediation recommendations.

11\. Record any errors or incomplete agent results.



Repeat the process for all five test cases.



\## 7. Evidence to Capture



Capture screenshots or recordings of:



\- Each of the five submitted bug reports.

\- Generated bug IDs.

\- Triage results.

\- Parsed exception and failure location.

\- Historical defect retrieval results.

\- Root-cause analysis.

\- Duplicate detection output.

\- Remediation recommendations.

\- Final structured diagnosis reports.

\- Backend logs showing orchestration status.



\## 8. Final Demonstration Summary



| Test | Bug Scenario | Language | Main Component |

|---|---|---|---|

| 1 | NullPointerException during login | Java | Authentication |

| 2 | KeyError during payment | Python | API / Backend |

| 3 | TypeError in dashboard | JavaScript | Frontend / UI |

| 4 | Database connection timeout | Python | Database |

| 5 | FileNotFoundException in reporting | Java | File / Storage |



\*\*Expected outcome:\*\* All five bug reports should be submitted successfully, receive unique bug IDs, and be processed through the available diagnosis pipeline.



The final demonstration should show the actual outputs returned by the application. Root-cause explanations and remediation suggestions must be treated as recommendations requiring developer verification, rather than guaranteed fixes.



