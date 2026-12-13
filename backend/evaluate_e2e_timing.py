
import json
import math
import statistics
import tempfile
import time
from pathlib import Path

from fastapi.testclient import TestClient

import app_database
import routes.bugs as bugs_module
from main import app


TEST_CASES = [
    {
        "title": "NullPointerException during user login",
        "project_name": "Authentication Service",
        "programming_language": "Java",
        "severity": "High",
        "description": (
            "The login service throws a NullPointerException "
            "when a user submits valid login credentials."
        ),
        "stack_trace": (
            "java.lang.NullPointerException: Cannot invoke "
            "User.getId() because user is null\n"
            "\tat com.example.auth.LoginService.authenticate("
            "LoginService.java:42)\n"
            "\tat com.example.auth.LoginController.login("
            "LoginController.java:28)"
        ),
        "error_logs": (
            "ERROR LoginService - Authentication failed\n"
            "java.lang.NullPointerException at LoginService.java:42"
        ),
    },
    {
        "title": "TypeError during CSV data processing",
        "project_name": "Data Processing Service",
        "programming_language": "Python",
        "severity": "Medium",
        "description": (
            "CSV processing fails when a row contains a missing "
            "value and the application attempts a string operation."
        ),
        "stack_trace": (
            "Traceback (most recent call last):\n"
            '  File "processor.py", line 35, in process_row\n'
            "    value.strip()\n"
            "TypeError: 'NoneType' object has no attribute 'strip'"
        ),
        "error_logs": (
            "ERROR: CSV row processing failed at processor.py:35"
        ),
    },
    {
        "title": "TypeError in payment validation",
        "project_name": "Payment Service",
        "programming_language": "JavaScript",
        "severity": "Critical",
        "description": (
            "Payment validation fails when the request payload "
            "does not contain the expected amount field."
        ),
        "stack_trace": (
            "TypeError: Cannot read properties of undefined "
            "(reading 'amount')\n"
            "    at validatePayment (C:\\app\\payment.js:25:18)\n"
            "    at processPayment (C:\\app\\server.js:48:12)"
        ),
        "error_logs": (
            "ERROR PaymentService - Payment validation failed\n"
            "TypeError at payment.js:25"
        ),
    },
]


def percentile(values, percentile_value):
    ordered = sorted(values)
    index = max(
        0,
        math.ceil(percentile_value * len(ordered)) - 1
    )
    return ordered[index]


def main():
    original_db_path = app_database.DB_PATH
    original_upload_dir = bugs_module.UPLOAD_DIR

    try:
        with tempfile.TemporaryDirectory(
            prefix="bug_e2e_timing_"
        ) as temp_directory:

            temp_root = Path(temp_directory)
            temp_db = temp_root / "test_bug_reports.db"
            temp_uploads = temp_root / "uploads"
            temp_uploads.mkdir()

            # Isolate submission database and uploaded files.
            app_database.DB_PATH = temp_db
            bugs_module.UPLOAD_DIR = temp_uploads

            results = []

            print("=" * 65)
            print("M4.3.7 END-TO-END API TIMING EVALUATION")
            print("=" * 65)
            print("Database: Temporary SQLite database")
            print("Uploads: Temporary directory")
            print("Agents: Actual application implementations")
            print("Historical retrieval: Existing read-only index")
            print()

            with TestClient(app) as client:

                for index, test_case in enumerate(
                    TEST_CASES, start=1
                ):
                    print(
                        f"Running test {index}/{len(TEST_CASES)}: "
                        f"{test_case['title']}"
                    )

                    start_time = time.perf_counter()

                    try:
                        response = client.post(
                            "/api/bugs",
                            data=test_case,
                            timeout=300
                        )

                        elapsed_ms = (
                            time.perf_counter() - start_time
                        ) * 1000

                        result = {
                            "test_case": index,
                            "title": test_case["title"],
                            "http_status": response.status_code,
                            "elapsed_ms": round(elapsed_ms, 2),
                        }

                        if response.status_code == 201:
                            body = response.json()

                            result.update({
                                "bug_id": body.get("bug_id"),
                                "orchestration_status": (
                                    body.get("orchestration_status")
                                ),
                                "triage_status": (
                                    body.get("triage_status")
                                ),
                                "log_analysis_status": (
                                    body.get("log_analysis_status")
                                ),
                                "root_cause_status": (
                                    body.get("root_cause_status")
                                ),
                                "duplicate_detection_status": (
                                    body.get(
                                        "duplicate_detection_status"
                                    )
                                ),
                                "remediation_status": (
                                    body.get("remediation_status")
                                ),
                                "retrieval_status": (
                                    body.get("retrieval_status")
                                ),
                                "verified_retrieval_status": (
                                    body.get(
                                        "verified_retrieval_status"
                                    )
                                ),
                            })

                        else:
                            result["response_body"] = (
                                response.text[:2000]
                            )

                        results.append(result)

                        print(
                            f"HTTP: {response.status_code} | "
                            f"Time: {elapsed_ms:.2f} ms"
                        )

                        if response.status_code == 201:
                            print(
                                "Orchestration:",
                                result["orchestration_status"]
                            )

                    except Exception as exc:
                        elapsed_ms = (
                            time.perf_counter() - start_time
                        ) * 1000

                        results.append({
                            "test_case": index,
                            "title": test_case["title"],
                            "elapsed_ms": round(elapsed_ms, 2),
                            "error": str(exc)[:2000],
                        })

                        print("REQUEST ERROR:", exc)

                    print("-" * 65)

            successful_http = [
                item for item in results
                if item.get("http_status") == 201
            ]

            completed = [
                item for item in successful_http
                if item.get("orchestration_status") == "completed"
            ]

            partial = [
                item for item in successful_http
                if item.get("orchestration_status") == "partial"
            ]

            failed = [
                item for item in successful_http
                if item.get("orchestration_status") == "failed"
            ]

            timings = [
                item["elapsed_ms"]
                for item in results
                if "elapsed_ms" in item
            ]

            print()
            print("=" * 65)
            print("BENCHMARK SUMMARY")
            print("=" * 65)

            print("Total requests:", len(results))
            print("HTTP 201 responses:", len(successful_http))
            print("Fully completed pipelines:", len(completed))
            print("Partially completed pipelines:", len(partial))
            print("Failed orchestrations:", len(failed))

            if timings:
                print()
                print("REQUEST TIMING (milliseconds)")
                print("Mean:", round(statistics.mean(timings), 2))
                print("Median:", round(statistics.median(timings), 2))
                print("P95:", round(percentile(timings, 0.95), 2))
                print("Minimum:", round(min(timings), 2))
                print("Maximum:", round(max(timings), 2))

            output = {
                "benchmark": "M4.3.7 End-to-End API Timing",
                "test_count": len(results),
                "http_201_count": len(successful_http),
                "fully_completed_count": len(completed),
                "partial_count": len(partial),
                "failed_orchestration_count": len(failed),
                "timing_ms": {
                    "mean": (
                        round(statistics.mean(timings), 2)
                        if timings else None
                    ),
                    "median": (
                        round(statistics.median(timings), 2)
                        if timings else None
                    ),
                    "p95": (
                        round(percentile(timings, 0.95), 2)
                        if timings else None
                    ),
                    "min": min(timings) if timings else None,
                    "max": max(timings) if timings else None,
                },
                "results": results,
            }

            output_path = Path(
                "e2e_timing_results.json"
            )

            output_path.write_text(
                json.dumps(output, indent=4),
                encoding="utf-8"
            )

            print()
            print("Detailed results saved to:", output_path)

            print()
            print(
                "Temporary database and uploaded files "
                "will now be removed."
            )

    finally:
        app_database.DB_PATH = original_db_path
        bugs_module.UPLOAD_DIR = original_upload_dir

    print("Original application paths restored.")
    print("Benchmark finished.")


if __name__ == "__main__":
    main()
