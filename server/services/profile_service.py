import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from server.models import Profile
from server.schemas.profile_schema import ProfileSyncRequest

async def sync_profile(session:AsyncSession, user_id:str, data:ProfileSyncRequest)-> Profile:
    user_uuid=uuid.UUID(user_id)
    result=await session.execute(select(Profile).where(Profile.id==user_uuid))
    profile = result.scalar_one_or_none()

    if profile is None:
        profile = Profile(
            id=user_uuid,
            email=data.email,
            first_name=data.first_name,
            last_name=data.last_name,
        )
        session.add(profile)
    else:
        profile.email=data.email
        if data.first_name is not None:
            profile.first_name=data.first_name
        if data.last_name is not None:
            profile.last_name=data.last_name
    
    await session.commit()
    await session.refresh(profile)
    return profile
    
