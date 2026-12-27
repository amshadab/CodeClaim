import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from server.database import get_session
from server.dependencies.auth import get_current_user_id
from server.schemas.learning_schema import LearningModuleResponse
from server.services.learning_service import (
    create_project_learning_modules,
    get_project_learning_modules,
    toggle_module_completion,
)

router = APIRouter(prefix="/api/projects/{project_id}/learning", tags=["Learning"])

@router.post("/generate",response_model=list[LearningModuleResponse])
async def generate_learning(
     project_id: uuid.UUID,
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
):
    return await create_project_learning_modules(
        session=session,
        user_id=user_id,
        project_id=project_id,
    )

@router.get("/", response_model=list[LearningModuleResponse])
async def list_learning_modules(
    project_id: uuid.UUID,
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
):
    return await get_project_learning_modules(
        session=session,
        user_id=user_id,
        project_id=project_id,
    )

@router.patch("/{module_id}/toggle", response_model=LearningModuleResponse)
async def toggle_learning_complete(
    project_id: uuid.UUID,
    module_id: uuid.UUID,
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
):
    return await toggle_module_completion(
        session=session,
        user_id=user_id,
        project_id=project_id,
        module_id=module_id,
    )