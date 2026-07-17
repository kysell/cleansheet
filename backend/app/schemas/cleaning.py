from pydantic import BaseModel, ConfigDict


class CleaningPreviewResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    filename: str
    columns: list[str]
    rowsBefore: int
    rowsAfter: int
    preview: list[dict[str, object]]
    changes: dict[str, int]
    invalidEmailCountAfter: int
    warnings: list[str]
