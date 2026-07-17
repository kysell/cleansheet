import json

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_trim_whitespace() -> None:
    payload = b"name\n  Alice  \n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": True,
                    "normalizeNames": False,
                    "normalizeEmails": False,
                    "normalizePhones": False,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["preview"][0]["name"] == "Alice"
    assert body["changes"]["whitespaceCellsTrimmed"] == 1


def test_name_normalization() -> None:
    payload = b"first_name\nalice smith\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": False,
                    "normalizeNames": True,
                    "normalizeEmails": False,
                    "normalizePhones": False,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["preview"][0]["first_name"] == "Alice Smith"
    assert body["changes"]["nameCellsNormalized"] == 1


def test_email_lowercase_normalization() -> None:
    payload = b"email\nAlice@Example.COM\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": False,
                    "normalizeNames": False,
                    "normalizeEmails": True,
                    "normalizePhones": False,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["preview"][0]["email"] == "alice@example.com"
    assert body["changes"]["emailCellsNormalized"] == 1


def test_phone_normalization_without_country_code() -> None:
    payload = b"phone\n+1 (555) 123-4567\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": False,
                    "normalizeNames": False,
                    "normalizeEmails": False,
                    "normalizePhones": True,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["preview"][0]["phone"] == "+15551234567"
    assert body["changes"]["phoneCellsNormalized"] == 1


def test_exact_duplicate_removal() -> None:
    payload = b"name,email\nAlice,alice@example.com\nAlice,alice@example.com\nBob,bob@example.com\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": False,
                    "normalizeNames": False,
                    "normalizeEmails": False,
                    "normalizePhones": False,
                    "removeExactDuplicates": True,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["rowsBefore"] == 3
    assert body["rowsAfter"] == 2
    assert body["changes"]["exactDuplicateRowsRemoved"] == 1


def test_normalized_duplicate_removal() -> None:
    payload = b"name\nAlice\n alice \nBob\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": True,
                    "normalizeNames": False,
                    "normalizeEmails": False,
                    "normalizePhones": False,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": True,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["rowsAfter"] == 2
    assert body["changes"]["normalizedDuplicateRowsRemoved"] == 1


def test_fully_empty_row_removal() -> None:
    payload = b"name,email\nAlice,alice@example.com\n,,\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": False,
                    "normalizeNames": False,
                    "normalizeEmails": False,
                    "normalizePhones": False,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": True,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["rowsAfter"] == 1
    assert body["changes"]["fullyEmptyRowsRemoved"] == 1


def test_invalid_options_json() -> None:
    response = client.post(
        "/api/files/clean-preview",
        data={"options": "{"},
        files={"file": ("sample.csv", b"name\nAlice\n", "text/csv")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid options JSON."


def test_unknown_option_fields() -> None:
    response = client.post(
        "/api/files/clean-preview",
        data={"options": json.dumps({"trimWhitespace": True, "unknown": True})},
        files={"file": ("sample.csv", b"name\nAlice\n", "text/csv")},
    )

    assert response.status_code == 400
    assert "Unknown option fields" in response.json()["detail"]


def test_preserve_column_order() -> None:
    payload = b"b,a,c\n1,2,3\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": False,
                    "normalizeNames": False,
                    "normalizeEmails": False,
                    "normalizePhones": False,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["columns"] == ["b", "a", "c"]


def test_preserve_invalid_email_values() -> None:
    payload = b"email\nnot-an-email\n"

    response = client.post(
        "/api/files/clean-preview",
        data={
            "options": json.dumps(
                {
                    "trimWhitespace": True,
                    "normalizeNames": False,
                    "normalizeEmails": True,
                    "normalizePhones": False,
                    "removeExactDuplicates": False,
                    "removeNormalizedDuplicates": False,
                    "removeFullyEmptyRows": False,
                }
            )
        },
        files={"file": ("sample.csv", payload, "text/csv")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["preview"][0]["email"] == "not-an-email"
    assert body["invalidEmailCountAfter"] == 1
