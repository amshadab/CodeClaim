import uuid
from datetime import datetime
from pydantic import BaseModel

class KeyFileItem(BaseModel):
    file_path: str
    responsibility: str

class ProjectAnalysisResponse(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    summary: str
    tech_stack: list[str]
    architecture: str
    key_files: list[KeyFileItem]
    created_at: datetime

    model_config = {"from_attributes": True}

class FileSelectionResult(BaseModel):
    files: list[str]


class ProjectAnalysisAIResult(BaseModel):
    summary: str
    tech_stack: list[str]
    architecture: str
    key_files: list[KeyFileItem]