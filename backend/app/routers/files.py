import csv
import io
import re
import unicodedata

from fastapi import APIRouter, File, Form, HTTPException, Response, UploadFile, status

from app.schemas.analysis import FileAnalysisResponse
from app.schemas.cleaning import CleaningPreviewResponse
from app.services.file_analyzer import analyze_file
from app.services.file_cleaner import clean_file, clean_file_with_frame, parse_options

router = APIRouter(prefix="/api", tags=["files"])

CSV_MEDIA_TYPE = "text/csv"
XLSX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _safe_filename_stem(filename: str) -> str:
    basename = filename.replace("\\", "/").rsplit("/", 1)[-1]
    stem = basename.rsplit(".", 1)[0]
    ascii_stem = unicodedata.normalize("NFKD", stem).encode("ascii", "ignore").decode("ascii")
    safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", ascii_stem).strip("._-")
    return safe_stem or "file"


def _download_response(content: bytes, filename: str, media_type: str) -> Response:
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _clean_upload(file: UploadFile, options: str):
    cleaning_options = parse_options(options)
    return clean_file_with_frame(file, cleaning_options)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "CleanSheet API"}


@router.post("/files/analyze", response_model=FileAnalysisResponse)
def analyze_upload_file(file: UploadFile = File(...)) -> FileAnalysisResponse:
    try:
        result = analyze_file(file)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return FileAnalysisResponse(**result)


@router.post("/files/clean-preview", response_model=CleaningPreviewResponse)
def clean_preview_upload_file(
    file: UploadFile = File(...),
    options: str = Form(...),
) -> CleaningPreviewResponse:
    try:
        cleaning_options = parse_options(options)
        result = clean_file(file, cleaning_options)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return CleaningPreviewResponse(**result)


@router.post("/files/clean-download")
def clean_download_upload_file(
    file: UploadFile = File(...),
    options: str = Form(...),
) -> Response:
    try:
        result, frame = _clean_upload(file, options)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    filename = str(result["filename"])
    suffix = filename.lower().rsplit(".", 1)[-1]
    safe_stem = _safe_filename_stem(filename)

    if suffix == "csv":
        content = frame.to_csv(index=False, sep=",").encode("utf-8-sig")
        return _download_response(content, f"{safe_stem}_cleaned.csv", CSV_MEDIA_TYPE)

    output = io.BytesIO()
    frame.to_excel(output, index=False, sheet_name="Cleaned Data")
    return _download_response(
        output.getvalue(),
        f"{safe_stem}_cleaned.xlsx",
        XLSX_MEDIA_TYPE,
    )


@router.post("/files/report-download")
def report_download_upload_file(
    file: UploadFile = File(...),
    options: str = Form(...),
) -> Response:
    try:
        result, _ = _clean_upload(file, options)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    changes = result["changes"]
    rows = [
        ("source", "filename", result["filename"]),
        ("dataset", "rows_before", result["rowsBefore"]),
        ("dataset", "rows_after", result["rowsAfter"]),
        ("dataset", "columns", len(result["columns"])),
        ("changes", "whitespace_cells_trimmed", changes["whitespaceCellsTrimmed"]),
        ("changes", "name_cells_normalized", changes["nameCellsNormalized"]),
        ("changes", "email_cells_normalized", changes["emailCellsNormalized"]),
        ("changes", "phone_cells_normalized", changes["phoneCellsNormalized"]),
        (
            "changes",
            "exact_duplicate_rows_removed",
            changes["exactDuplicateRowsRemoved"],
        ),
        (
            "changes",
            "normalized_duplicate_rows_removed",
            changes["normalizedDuplicateRowsRemoved"],
        ),
        ("changes", "fully_empty_rows_removed", changes["fullyEmptyRowsRemoved"]),
        ("quality", "invalid_email_count_after", result["invalidEmailCountAfter"]),
    ]

    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("category", "metric", "value"))
    writer.writerows(rows)
    content = output.getvalue().encode("utf-8")
    safe_stem = _safe_filename_stem(str(result["filename"]))
    return _download_response(
        content,
        f"{safe_stem}_cleaning_report.csv",
        CSV_MEDIA_TYPE,
    )
