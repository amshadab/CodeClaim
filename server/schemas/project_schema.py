import uuid
from datetime import datetime
from pydantic import BaseModel,HttpUrl

class ProjectCreateRequest(BaseModel):
    github_url: HttpUrl

class ProjectResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    github_url: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}