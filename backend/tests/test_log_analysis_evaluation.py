
import pytest

from agents.log_analysis_agent import analyze_logs


def make_bug(
    title,
    description,
    programming_language,
    stack_trace="",
    error_logs=""
):
    return {
        "title": title,
        "description": description,
        "programming_language": programming_language,
        "stack_trace": stack_trace,
        "error_logs": error_logs,
    }


def test_python_exception_extraction():
    bug = make_bug(
        "Python application failure",
        "Application crashes during request processing.",
        "Python",
        stack_trace=(
            'Traceback (most recent call last):\n'
            '  File "app.py", line 25, in process_request\n'
            '    raise ValueError("Invalid input")\n'
            'ValueError: Invalid input'
        )
    )

    result = analyze_logs(bug)

    assert result.exception_type == "ValueError"
    assert result.failure_file == "app.py"
    assert result.line_number == 25
    assert result.error_message


def test_java_exception_extraction():
    bug = make_bug(
        "Java login failure",
        "Login service throws a null pointer exception.",
        "Java",
        stack_trace=(
            "java.lang.NullPointerException: User object is null\n"
            "\tat com.example.LoginService.authenticate(LoginService.java:42)\n"
        )
    )

    result = analyze_logs(bug)

    assert result.exception_type.endswith("NullPointerException")
    assert result.failure_file == "LoginService.java"
    assert result.line_number == 42
    assert result.error_message


def test_nodejs_exception_extraction():
    bug = make_bug(
        "Node.js API failure",
        "API crashes because a property is undefined.",
        "JavaScript",
        stack_trace=(
            "TypeError: Cannot read properties of undefined\n"
            "    at processRequest (C:\\app\\server.js:18:10)\n"
        )
    )

    result = analyze_logs(bug)

    assert result.exception_type == "TypeError"
    assert result.failure_file.endswith("server.js")
    assert result.line_number == 18
    assert result.error_message


def test_error_log_analysis_without_stack_trace():
    bug = make_bug(
        "Database connection failure",
        "Database connection is refused.",
        "Python",
        error_logs=(
            "ERROR: Connection refused\n"
            "Database connection failed"
        )
    )

    result = analyze_logs(bug)

    assert result is not None
    assert isinstance(result.missing_information, list)
    assert isinstance(result.evidence, list)
    assert 0 <= result.confidence <= 1


def test_missing_logs_and_stack_trace():
    bug = make_bug(
        "Unknown application failure",
        "Application stopped working unexpectedly.",
        "Python"
    )

    result = analyze_logs(bug)

    assert result is not None
    assert isinstance(result.missing_information, list)
    assert isinstance(result.reasoning, str)
    assert 0 <= result.confidence <= 1


def test_log_analysis_output_schema():
    bug = make_bug(
        "File processing error",
        "File processing fails because of an invalid path.",
        "Python",
        stack_trace=(
            'Traceback (most recent call last):\n'
            '  File "file_handler.py", line 56, in read_file\n'
            'FileNotFoundError: File not found'
        )
    )

    result = analyze_logs(bug)

    assert result.exception_type
    assert isinstance(result.error_message, str)
    assert isinstance(result.probable_code_path, list)
    assert isinstance(result.evidence, list)
    assert isinstance(result.missing_information, list)
    assert isinstance(result.reasoning, str)
    assert 0 <= result.confidence <= 1
    assert result.agent_version


def test_line_number_extraction():
    bug = make_bug(
        "Application exception",
        "Failure occurs inside payment processing.",
        "Java",
        stack_trace=(
            "java.lang.IllegalArgumentException: Invalid amount\n"
            "\tat com.example.PaymentService.process(PaymentService.java:87)"
        )
    )

    result = analyze_logs(bug)

    assert result.line_number == 87
    assert result.failure_file == "PaymentService.java"


def test_failure_method_and_class_extraction():
    bug = make_bug(
        "Authentication error",
        "Authentication method fails.",
        "Java",
        stack_trace=(
            "java.lang.NullPointerException: Null user\n"
            "\tat com.example.LoginService.authenticate(LoginService.java:42)"
        )
    )

    result = analyze_logs(bug)

    assert result.failure_class
    assert result.failure_method
    assert result.failure_file
