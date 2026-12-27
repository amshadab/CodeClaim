import uuid
from datetime import datetime
from pydantic import BaseModel


class LearningModuleAIItem(BaseModel):
    level: str
    title: str
    content: str
    related_files: list[str]


class LearningModulesAIResult(BaseModel):
    modules: list[LearningModuleAIItem]


class LearningModuleResponse(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    order_index: int
    level: str
    title: str
    content: str
    related_files: list[str]
    is_completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}