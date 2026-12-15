import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr

class ProfileSyncRequest(BaseModel):
    email: EmailStr
    first_name: str | None = None
    last_name: str | None = None

class ProfileResponse(BaseModel):
    id: uuid.UUID
    email: str
    first_name: str | None = None
    last_name: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}