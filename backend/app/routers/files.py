from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.schemas.analysis import FileAnalysisResponse
from app.schemas.cleaning import CleaningPreviewResponse
from app.services.file_analyzer import analyze_file
from app.services.file_cleaner import clean_file, parse_options

router = APIRouter(prefix="/api", tags=["files"])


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
