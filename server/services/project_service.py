import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from server.models import Project
from server.services.github_service import fetch_repo_files, parse_github_url
from server.exceptions.app_exception import AppException

async def create_project(session:AsyncSession,user_id:str,github_url:str)->Project:
    owner,repo = parse_github_url(github_url)

    await fetch_repo_files(owner,repo)

    project=Project(
        user_id=uuid.UUID(user_id),
        name=f"{owner}/{repo}",
        github_url=f"https://github.com/{owner}/{repo}",
        status="pending",
    )
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return project

async def get_user_projects(session:AsyncSession,user_id:str)->list[Project]:
    result = await session.execute(
        select(Project)
        .where(Project.user_id == uuid.UUID(user_id))
        .order_by(Project.created_at.desc())
    )
    return list(result.scalars().all())
   
async def get_owned_project(session:AsyncSession,user_id:str,project_id:uuid.UUID)->Project:
    result= await session.execute(
        select(Project).where(Project.id == project_id,
            Project.user_id == uuid.UUID(user_id),)
    )
    project=result.scalar_one_or_none()
    if project is None:
        raise AppException("Project not found", status_code=404)
    return project