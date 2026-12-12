from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from server.models import Profile
from server.schemas.profile_schema import ProfileUpdate

async def get_profile_by_user_id( user_id: str,
    db: AsyncSession):
    result =await db.execute(
        select(Profile).where(Profile.id==UUID(user_id))
    )
    return result.scalar_one_or_none()

async def update_profile(user_id: str,
    profile_data: ProfileUpdate,
    db: AsyncSession):
    result = await db.execute(
        select(Profile).where(Profile.id == UUID(user_id))
    )
    profile=result.scalar_one_or_none()
    
    if profile is None:
        return None
    profile.username = profile_data.username
    profile.first_name = profile_data.first_name
    profile.last_name = profile_data.last_name
    await db.commit()
    await db.refresh(profile)

    return profile
    
    