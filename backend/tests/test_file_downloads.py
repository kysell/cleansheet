import csv
import io
import json

from fastapi.testclient import TestClient
from openpyxl import Workbook, load_workbook

from app.main import app

client = TestClient(app)

ALL_OPTIONS = {
    "trimWhitespace": True,
    "normalizeNames": True,
    "normalizeEmails": True,
    "normalizePhones": True,
    "removeExactDuplicates": True,
    "removeNormalizedDuplicates": True,
    "removeFullyEmptyRows": True,
}


def _post(path: str, filename: str, content: bytes, options: object = ALL_OPTIONS):
    return client.post(
        path,
        data={"options": json.dumps(options)},
        files={"file": (filename, content)},
    )


def test_cleaned_csv_download() -> None:
    payload = (
        b"name,email,phone\n"
        b"  alice smith  ,Alice@Example.COM,+1 (555) 123-4567\n"
        b"alice smith,alice@example.com,+15551234567\n"
    )

    response = _post("/api/files/clean-download", "customers.csv", payload)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["content-disposition"] == (
        'attachment; filename="customers_cleaned.csv"'
    )
    assert response.content.startswith(b"\xef\xbb\xbf")

    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))
    assert rows == [
        ["name", "email", "phone"],
        ["Alice Smith", "alice@example.com", "+15551234567"],
    ]
    assert rows[0] == ["name", "email", "phone"]


def test_content_disposition_is_exposed_to_frontend() -> None:
    response = client.post(
        "/api/files/clean-download",
        data={"options": json.dumps(ALL_OPTIONS)},
        files={"file": ("customers.csv", b"name\nAlice\n")},
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-expose-headers"] == "Content-Disposition"


def test_download_filename_is_sanitized() -> None:
    response = _post(
        "/api/files/clean-download",
        "../unsafe name.csv",
        b"name\nAlice\n",
    )

    assert response.status_code == 200
    assert response.headers["content-disposition"] == (
        'attachment; filename="unsafe_name_cleaned.csv"'
    )


def test_cleaned_xlsx_is_readable_and_uses_cleaned_data_worksheet() -> None:
    source = io.BytesIO()
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.append(["name", "email"])
    worksheet.append(["alice smith", "Alice@Example.COM"])
    workbook.save(source)

    response = _post("/api/files/clean-download", "customers.xlsx", source.getvalue())

    assert response.status_code == 200
    assert response.headers["content-type"] == (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert response.headers["content-disposition"] == (
        'attachment; filename="customers_cleaned.xlsx"'
    )

    cleaned_workbook = load_workbook(io.BytesIO(response.content), read_only=True)
    assert cleaned_workbook.sheetnames == ["Cleaned Data"]
    cleaned_worksheet = cleaned_workbook["Cleaned Data"]
    assert list(cleaned_worksheet.values) == [
        ("name", "email"),
        ("Alice Smith", "alice@example.com"),
    ]


def test_cleaning_report_is_valid_csv_with_correct_counts() -> None:
    payload = (
        b"name,email,phone\n"
        b"  alice smith  ,Alice@Example.COM,+1 (555) 123-4567\n"
        b"alice smith,alice@example.com,+15551234567\n"
        b",,\n"
        b"Bob,not-an-email,\n"
    )

    response = _post("/api/files/report-download", "customers.csv", payload)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["content-disposition"] == (
        'attachment; filename="customers_cleaning_report.csv"'
    )

    rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8"))))
    assert rows[0] == {
        "category": "source",
        "metric": "filename",
        "value": "customers.csv",
    }
    report = {(row["category"], row["metric"]): row["value"] for row in rows}
    assert report == {
        ("source", "filename"): "customers.csv",
        ("dataset", "rows_before"): "4",
        ("dataset", "rows_after"): "2",
        ("dataset", "columns"): "3",
        ("changes", "whitespace_cells_trimmed"): "1",
        ("changes", "name_cells_normalized"): "2",
        ("changes", "email_cells_normalized"): "1",
        ("changes", "phone_cells_normalized"): "1",
        ("changes", "exact_duplicate_rows_removed"): "1",
        ("changes", "normalized_duplicate_rows_removed"): "0",
        ("changes", "fully_empty_rows_removed"): "1",
        ("quality", "invalid_email_count_after"): "1",
    }


def test_download_endpoints_reject_invalid_options() -> None:
    for path in ("/api/files/clean-download", "/api/files/report-download"):
        response = client.post(
            path,
            data={"options": "{"},
            files={"file": ("sample.csv", b"name\nAlice\n", "text/csv")},
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid options JSON."


def test_download_endpoints_reject_unsupported_formats() -> None:
    for path in ("/api/files/clean-download", "/api/files/report-download"):
        response = _post(path, "sample.txt", b"name\nAlice\n")

        assert response.status_code == 400
        assert "Unsupported file type" in response.json()["detail"]


def test_preview_and_download_return_matching_cleaned_rows() -> None:
    payload = b"name,email\n alice smith ,Alice@Example.COM\nBob,bob@example.com\n"

    preview_response = _post("/api/files/clean-preview", "customers.csv", payload)
    download_response = _post("/api/files/clean-download", "customers.csv", payload)

    assert preview_response.status_code == 200
    assert download_response.status_code == 200

    preview = preview_response.json()
    downloaded_rows = list(
        csv.DictReader(io.StringIO(download_response.content.decode("utf-8-sig")))
    )
    assert downloaded_rows == preview["preview"]
    assert len(downloaded_rows) == preview["rowsAfter"]
