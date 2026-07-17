from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.schemas.analysis import FileAnalysisResponse
from app.services.file_analyzer import analyze_file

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
