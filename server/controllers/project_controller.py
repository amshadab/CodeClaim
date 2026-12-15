from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from server.database import get_session
from server.dependencies.auth import get_current_user_id
from server.schemas.project_schema import ProjectCreateRequest, ProjectResponse
from server.services.project_service import create_project, get_user_projects

router = APIRouter(prefix="/api/projects", tags=["Projects"])

@router.post("/",response_model=ProjectResponse,status_code=201)
async def import_project(data:ProjectCreateRequest, user_id:str=Depends(get_current_user_id),session:AsyncSession=Depends(get_session)):
    return await create_project(session=session,user_id=user_id,github_url=str(data.github_url))

@router.get("/",response_model=list[ProjectResponse])
async def list_projects(user_id:str=Depends(get_current_user_id),session:AsyncSession=Depends(get_session)):
    return await get_user_projects(session=session,user_id=user_id)