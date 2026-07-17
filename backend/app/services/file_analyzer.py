from __future__ import annotations

import io
import re
from datetime import date, datetime
from typing import Any

import pandas as pd
from fastapi import UploadFile

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _normalize_value(value: Any) -> Any:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime().isoformat()
    if isinstance(value, (str, int, float, bool)):
        return value
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:  # pragma: no cover - defensive fallback
            return str(value)
    return str(value)


def _is_empty_value(value: Any) -> bool:
    if value is None:
        return True
    if pd.isna(value):
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def _is_email(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        text = value.strip()
    else:
        text = str(value).strip()
    return bool(EMAIL_PATTERN.fullmatch(text))


def analyze_file(upload_file: UploadFile) -> dict[str, Any]:
    if upload_file.filename is None:
        raise ValueError("File name is required.")

    suffix = upload_file.filename.lower().rsplit(".", 1)[-1]
    if suffix not in {"csv", "xlsx"}:
        raise ValueError("Unsupported file type. Supported formats are .csv and .xlsx.")

    contents = upload_file.file.read()
    if len(contents) == 0:
        raise ValueError("File is empty.")
    if len(contents) > MAX_FILE_SIZE_BYTES:
        raise ValueError("File exceeds the 10 MB limit.")

    if suffix == "csv":
        frame = pd.read_csv(io.BytesIO(contents))
    else:
        frame = pd.read_excel(io.BytesIO(contents), sheet_name=0)

    if frame.empty:
        raise ValueError("File is empty.")

    frame = frame.copy()
    frame.columns = [str(column) for column in frame.columns]

    preview_rows = []
    for _, row in frame.head(10).iterrows():
        preview_rows.append({key: _normalize_value(value) for key, value in row.items()})

    duplicate_row_count = int(frame.duplicated().sum())

    empty_cells_by_column: dict[str, int] = {}
    empty_cell_count = 0
    for column in frame.columns:
        column_values = frame[column]
        empty_count = int(column_values.apply(_is_empty_value).sum())
        empty_cells_by_column[column] = empty_count
        empty_cell_count += empty_count

    detected_email_columns = [
        column
        for column in frame.columns
        if any(term in column.lower() for term in ("email", "e-mail", "mail"))
    ]

    invalid_emails_by_column: dict[str, list[str]] = {}
    invalid_email_count = 0
    for column in detected_email_columns:
        invalid_values: list[str] = []
        for value in frame[column].tolist():
            if _is_empty_value(value):
                continue
            if not _is_email(value):
                invalid_values.append(str(value))
        invalid_emails_by_column[column] = invalid_values
        invalid_email_count += len(invalid_values)

    return {
        "filename": upload_file.filename,
        "fileType": suffix,
        "rowCount": int(len(frame.index)),
        "columnCount": int(len(frame.columns)),
        "columns": [str(column) for column in frame.columns],
        "preview": preview_rows,
        "duplicateRowCount": duplicate_row_count,
        "emptyCellCount": empty_cell_count,
        "emptyCellsByColumn": empty_cells_by_column,
        "detectedEmailColumns": detected_email_columns,
        "invalidEmailCount": invalid_email_count,
        "invalidEmailsByColumn": invalid_emails_by_column,
    }
