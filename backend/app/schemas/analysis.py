from pydantic import BaseModel, ConfigDict


class FileAnalysisResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    filename: str
    fileType: str
    rowCount: int
    columnCount: int
    columns: list[str]
    preview: list[dict[str, object]]
    duplicateRowCount: int
    emptyCellCount: int
    emptyCellsByColumn: dict[str, int]
    detectedEmailColumns: list[str]
    invalidEmailCount: int
    invalidEmailsByColumn: dict[str, list[str]]
