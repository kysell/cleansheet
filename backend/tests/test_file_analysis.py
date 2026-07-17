from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_valid_csv_upload() -> None:
    payload = b"first_name,email,age\nAlice,alice@example.com,30\nBob,bob@example.com,25\n"

    response = client.post(
        "/api/files/analyze",
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "sample.csv"
    assert body["fileType"] == "csv"
    assert body["rowCount"] == 2
    assert body["columnCount"] == 3
    assert body["columns"] == ["first_name", "email", "age"]
    assert body["detectedEmailColumns"] == ["email"]
    assert body["invalidEmailCount"] == 0


def test_unsupported_file_extension() -> None:
    response = client.post(
        "/api/files/analyze",
        files={"file": ("sample.txt", b"not-a-supported-file", "text/plain")},
    )

    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_empty_file() -> None:
    response = client.post(
        "/api/files/analyze",
        files={"file": ("empty.csv", b"", "text/csv")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "File is empty."


def test_duplicate_detection() -> None:
    payload = b"name,email\nAlice,alice@example.com\nAlice,alice@example.com\nBob,bob@example.com\n"

    response = client.post(
        "/api/files/analyze",
        files={"file": ("duplicates.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["duplicateRowCount"] == 1


def test_missing_value_detection() -> None:
    payload = b"name,email\nAlice,\nBob,bob@example.com\n"

    response = client.post(
        "/api/files/analyze",
        files={"file": ("missing.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["emptyCellCount"] == 1
    assert body["emptyCellsByColumn"] == {"name": 0, "email": 1}
