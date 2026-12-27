import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from server.exceptions.app_exception import AppException
from server.models import LearningModule
from server.services.analysis_service import get_project_analysis
from server.services.gemini_service import generate_learning_modules
from server.services.github_service import fetch_selected_files, parse_github_url
from server.services.project_service import get_owned_project

async def get_project_learning_modules(session: AsyncSession,
    user_id: str,
    project_id: uuid.UUID,)->list[LearningModule]:
    await get_owned_project(session,user_id,project_id)

    result =await session.execute(
        select(LearningModule).where(LearningModule.project_id==project_id).order_by(LearningModule.order_index.asc())
    )
    return list(result.scalars().all())

async def create_project_learning_modules(
    session: AsyncSession,
    user_id: str,
    project_id: uuid.UUID,)-> list[LearningModule]:

    project = await get_owned_project(session, user_id, project_id)
    existing = await get_project_learning_modules(session, user_id, project_id)
    if existing:
        return existing

    analysis = await get_project_analysis(session, user_id, project_id)
    key_file_paths = [
        item["file_path"] for item in analysis.key_files if "file_path" in item
    ]

    owner,repo= parse_github_url(project.github_url)
    files_content = await fetch_selected_files(owner, repo, key_file_paths)

    ai_result = await generate_learning_modules(
        repo_name=project.name,
        summary=analysis.summary,
        tech_stack=analysis.tech_stack,
        architecture=analysis.architecture,
        files_content=files_content,
    )
    modules: list[LearningModule] = []

    for index, item in enumerate(ai_result.modules, start=1):
        module = LearningModule(
            project_id=project.id,
            order_index=index,
            level=item.level,
            title=item.title,
            content=item.content,
            related_files=item.related_files,
        )
        session.add(module)
        modules.append(module)

    await session.commit()
    for module in modules:
        await session.refresh(module)
    
    return modules

async def toggle_module_completion(
    session: AsyncSession,
    user_id: str,
    project_id: uuid.UUID,
    module_id: uuid.UUID,
)->LearningModule:
    await get_owned_project(session,user_id,project_id)
    result = await session.execute(
        select(LearningModule).where(
        LearningModule.id == module_id,
        LearningModule.project_id == project_id,
    ))
    module = result.scalar_one_or_none()
    if module is None:
        raise AppException("Learning module not found", status_code=404)

    module.is_completed = not module.is_completed
    await session.commit()
    await session.refresh(module)
    return module
