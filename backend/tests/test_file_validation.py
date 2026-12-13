
import pytest

from test_end_to_end_pipeline import isolated_client, valid_bug_data


@pytest.mark.parametrize(
    "filename,content,content_type",
    [
        ("trace.txt", b"Application error at line 42", "text/plain"),
        ("server.log", b"ERROR NullPointerException", "text/plain"),
        ("report.json", b'{"error": "NullPointerException"}', "application/json"),
        ("errors.csv", b"timestamp,error\n12:00,Database failure", "text/csv"),
        ("report.pdf", b"%PDF-1.4\nTest PDF content", "application/pdf"),
    ],
)
def test_supported_file_formats(
    isolated_client, filename, content, content_type
):
    client, _, upload_dir = isolated_client

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=[
            ("files", (filename, content, content_type))
        ],
    )

    assert response.status_code == 201, response.text

    result = response.json()
    assert len(result["attachments"]) == 1
    assert result["attachments"][0]["original_name"] == filename
    assert result["attachments"][0]["file_size"] == len(content)
    assert len(list(upload_dir.iterdir())) == 1


@pytest.mark.parametrize(
    "filename,content",
    [
        ("invalid.json", b"{invalid json"),
        ("invalid.txt", b"\xff\xfe\xfa"),
        ("invalid.log", b"\xff\xfe\xfa"),
        ("invalid.csv", b"\xff\xfe\xfa"),
        ("invalid.pdf", b"This is not a PDF"),
    ],
)
def test_invalid_file_contents(isolated_client, filename, content):
    client, _, upload_dir = isolated_client

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=[
            ("files", (filename, content, "application/octet-stream"))
        ],
    )

    assert response.status_code == 400, response.text
    assert list(upload_dir.iterdir()) == []


def test_maximum_file_count_allowed(isolated_client):
    client, _, _ = isolated_client

    files = [
        ("files", (f"trace{i}.txt", b"Valid log content", "text/plain"))
        for i in range(5)
    ]

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=files,
    )

    assert response.status_code == 201, response.text
    assert len(response.json()["attachments"]) == 5


def test_exceeding_maximum_file_count(isolated_client):
    client, _, upload_dir = isolated_client

    files = [
        ("files", (f"trace{i}.txt", b"Valid log content", "text/plain"))
        for i in range(6)
    ]

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=files,
    )

    assert response.status_code == 400, response.text
    assert list(upload_dir.iterdir()) == []


def test_file_exceeding_10mb_limit(isolated_client):
    client, _, upload_dir = isolated_client

    oversized_content = b"A" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=[
            ("files", ("large.txt", oversized_content, "text/plain"))
        ],
    )

    assert response.status_code == 413, response.text
    assert list(upload_dir.iterdir()) == []


def test_total_upload_exceeding_25mb_limit(isolated_client):
    client, _, upload_dir = isolated_client

    content = b"A" * (6 * 1024 * 1024)

    files = [
        ("files", (f"large{i}.txt", content, "text/plain"))
        for i in range(5)
    ]

    response = client.post(
        "/api/bugs",
        data=valid_bug_data(),
        files=files,
    )

    assert response.status_code == 413, response.text
    assert list(upload_dir.iterdir()) == []
