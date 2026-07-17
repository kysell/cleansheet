from __future__ import annotations

import csv
import io
import json
import re
from datetime import date, datetime
from typing import Any

import pandas as pd
from fastapi import UploadFile
from pydantic import BaseModel, ConfigDict, Field, ValidationError

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
NAME_TOKENS = ("name", "first_name", "last_name", "full_name", "contact")
PHONE_TOKENS = ("phone", "mobile", "telephone", "tel")


class CleaningOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    trimWhitespace: bool = Field(default=True)
    normalizeNames: bool = Field(default=True)
    normalizeEmails: bool = Field(default=True)
    normalizePhones: bool = Field(default=True)
    removeExactDuplicates: bool = Field(default=True)
    removeNormalizedDuplicates: bool = Field(default=True)
    removeFullyEmptyRows: bool = Field(default=True)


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


def _collapse_internal_spaces(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip())


def _normalize_name(value: Any) -> Any:
    if value is None or pd.isna(value):
        return None
    if not isinstance(value, str):
        return value
    text = _collapse_internal_spaces(value)
    if not text:
        return None
    return " ".join(part.capitalize() for part in text.split(" "))


def _normalize_email(value: Any) -> Any:
    if value is None or pd.isna(value):
        return None
    if not isinstance(value, str):
        return str(value)
    return value.strip().lower()


def _normalize_phone(value: Any) -> Any:
    if value is None or pd.isna(value):
        return None
    if not isinstance(value, str):
        return value
    text = value.strip()
    if not text:
        return None
    cleaned = re.sub(r"[\s()\-]", "", text)
    if cleaned.startswith("+"):
        return "+" + cleaned[1:]
    return cleaned


def _is_email(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        text = value.strip()
    else:
        text = str(value).strip()
    return bool(EMAIL_PATTERN.fullmatch(text))


def _is_name_column(column_name: str) -> bool:
    normalized = column_name.lower()
    return any(token in normalized for token in NAME_TOKENS)


def _is_phone_column(column_name: str) -> bool:
    normalized = column_name.lower()
    return any(token in normalized for token in PHONE_TOKENS)


def parse_options(raw_options: str) -> CleaningOptions:
    if not raw_options:
        raise ValueError("Invalid options JSON.")

    try:
        payload = json.loads(raw_options)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid options JSON.") from exc

    if not isinstance(payload, dict):
        raise ValueError("Invalid options JSON.")

    try:
        return CleaningOptions.model_validate(payload)
    except ValidationError as exc:
        detail = str(exc)
        if "Extra inputs are not permitted" in detail:
            raise ValueError("Unknown option fields are not allowed.") from exc
        raise ValueError("Invalid options JSON.") from exc


def clean_file_with_frame(
    upload_file: UploadFile,
    options: CleaningOptions,
) -> tuple[dict[str, Any], pd.DataFrame]:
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
        text = contents.decode("utf-8")
        rows = []
        for row in csv.reader(io.StringIO(text)):
            if not row:
                continue
            rows.append(row)
        if not rows:
            raise ValueError("File is empty.")
        header = rows[0]
        data_rows = []
        for row in rows[1:]:
            if len(row) < len(header):
                row = row + [""] * (len(header) - len(row))
            elif len(row) > len(header):
                row = row[: len(header)]
            data_rows.append(row)
        frame = pd.DataFrame(data_rows, columns=header)
    else:
        frame = pd.read_excel(io.BytesIO(contents), sheet_name=0)

    if frame.empty:
        raise ValueError("File is empty.")

    frame = frame.copy()
    frame.columns = [str(column) for column in frame.columns]

    original_columns = list(frame.columns)
    rows_before = int(len(frame.index))

    changes = {
        "whitespaceCellsTrimmed": 0,
        "nameCellsNormalized": 0,
        "emailCellsNormalized": 0,
        "phoneCellsNormalized": 0,
        "exactDuplicateRowsRemoved": 0,
        "normalizedDuplicateRowsRemoved": 0,
        "fullyEmptyRowsRemoved": 0,
    }

    for column in original_columns:
        if options.trimWhitespace:
            for index, value in frame[column].items():
                if isinstance(value, str) and value.strip() != value:
                    updated = _collapse_internal_spaces(value)
                    frame.at[index, column] = updated
                    changes["whitespaceCellsTrimmed"] += 1

        if options.normalizeNames and _is_name_column(column):
            for index, value in frame[column].items():
                if value is None or pd.isna(value):
                    continue
                if not isinstance(value, str):
                    continue
                normalized = _normalize_name(value)
                if normalized is not None and normalized != value:
                    frame.at[index, column] = normalized
                    changes["nameCellsNormalized"] += 1

        if options.normalizeEmails and any(
            term in column.lower() for term in ("email", "e-mail", "mail")
        ):
            for index, value in frame[column].items():
                if value is None or pd.isna(value):
                    continue
                if not isinstance(value, str):
                    continue
                normalized = _normalize_email(value)
                if normalized is not None and normalized != value:
                    frame.at[index, column] = normalized
                    changes["emailCellsNormalized"] += 1

        if options.normalizePhones and _is_phone_column(column):
            for index, value in frame[column].items():
                if value is None or pd.isna(value):
                    continue
                if not isinstance(value, str):
                    continue
                normalized = _normalize_phone(value)
                if normalized is not None and normalized != value:
                    frame.at[index, column] = normalized
                    changes["phoneCellsNormalized"] += 1

    if options.removeExactDuplicates:
        before_exact = len(frame.index)
        frame = frame.drop_duplicates(keep="first")
        changes["exactDuplicateRowsRemoved"] = before_exact - len(frame.index)

    current_rows = len(frame.index)

    if options.removeNormalizedDuplicates:
        normalized_rows: list[tuple[Any, ...]] = []
        kept_indices: list[int] = []
        for index, row in frame.iterrows():
            normalized_row = []
            for value in row.tolist():
                if value is None or pd.isna(value):
                    normalized_row.append(None)
                elif isinstance(value, str):
                    normalized_row.append(value.strip().lower())
                else:
                    normalized_row.append(str(value).strip().lower())
            normalized_tuple = tuple(normalized_row)
            if normalized_tuple not in normalized_rows:
                normalized_rows.append(normalized_tuple)
                kept_indices.append(index)
        frame = frame.loc[kept_indices]
        changes["normalizedDuplicateRowsRemoved"] = current_rows - len(frame.index)

    if options.removeFullyEmptyRows:
        keep_mask = []
        for _, row in frame.iterrows():
            if all(_is_empty_value(value) for value in row.tolist()):
                keep_mask.append(False)
            else:
                keep_mask.append(True)
        frame = frame[keep_mask]
        changes["fullyEmptyRowsRemoved"] = (
            current_rows - len(frame.index)
        ) - changes["normalizedDuplicateRowsRemoved"]

    cleaned_rows = []
    for _, row in frame.head(10).iterrows():
        cleaned_rows.append({key: _normalize_value(value) for key, value in row.items()})

    invalid_email_count_after = 0
    for column in original_columns:
        if any(term in column.lower() for term in ("email", "e-mail", "mail")):
            invalid_email_count_after += sum(
                1
                for value in frame[column].tolist()
                if not _is_empty_value(value) and not _is_email(value)
            )

    result = {
        "filename": upload_file.filename,
        "columns": original_columns,
        "rowsBefore": rows_before,
        "rowsAfter": int(len(frame.index)),
        "preview": cleaned_rows,
        "changes": changes,
        "invalidEmailCountAfter": invalid_email_count_after,
        "warnings": [],
    }
    return result, frame.reset_index(drop=True)


def clean_file(upload_file: UploadFile, options: CleaningOptions) -> dict[str, Any]:
    result, _ = clean_file_with_frame(upload_file, options)
    return result
