import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from server.exceptions.app_exception import AppException
from server.models import Project, ProjectAnalysis
from server.services.gemini_service import analyze_project_code, select_important_files
from server.services.github_service import (
    fetch_repo_files,
    fetch_selected_files,
    parse_github_url,
)

async def _get_owned_project(
    session: AsyncSession, user_id: str, project_id: uuid.UUID
) -> Project:
    result = await session.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == uuid.UUID(user_id),
        )
    )
    project = result.scalar_one_or_none()
    if project is None:
        raise AppException("Project not found", status_code=404)
    return project

async def run_project_analysis(session:AsyncSession, user_id:str, project_id:uuid.UUID,)->ProjectAnalysis:
    project=await _get_owned_project(session,user_id,project_id)

    existing = await session.execute(
        select(ProjectAnalysis).where(ProjectAnalysis.project_id==project.id)
    )
    cached=existing.scalar_one_or_none()
    if cached is not None:
        return cached
    project.status="analyzing"
    await session.commit()

    try:
        owner,repo=parse_github_url(project.github_url)
        all_files=await fetch_repo_files(owner,repo)

        selected_files=await select_important_files(project.name,all_files)

        files_content = await fetch_selected_files(owner,repo,selected_files)

        ai_result = await analyze_project_code(project.name,files_content)

        analysis = ProjectAnalysis(
            project_id=project.id,
            summary=ai_result.summary,
            tech_stack=ai_result.tech_stack,
            architecture=ai_result.architecture,
            key_files=[item.model_dump() for item in ai_result.key_files],
        )
        project.status = "ready"
        session.add(analysis)
        await session.commit()
        await session.refresh(analysis)
        return analysis
    except Exception:
        project.status="failed"
        await session.commit()
        raise

async def get_project_analysis(session:AsyncSession,user_id:str,project_id:uuid.UUID,)->ProjectAnalysis:
    await _get_owned_project(session,user_id,project_id)
    result = await session.execute(
        select(ProjectAnalysis).where(ProjectAnalysis.project_id==project_id)
    )
    analysis = result.scalar_one_or_none()

    if analysis is None:
        raise AppException("Project has not been analyzed yet.", status_code=404)
    return analysis