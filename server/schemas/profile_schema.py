from pydantic import BaseModel, Field, ConfigDict


class ProfileUpdate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    first_name: str | None = Field(default=None, max_length=50)
    last_name: str | None = Field(default=None, max_length=50)


class ProfileResponse(BaseModel):
    id: str
    username: str
    first_name: str | None
    last_name: str | None

    model_config = ConfigDict(from_attributes=True)