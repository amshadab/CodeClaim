from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from server.database import get_session
from server.dependencies.auth import get_current_user_id
from server.schemas.profile_schema import ProfileResponse, ProfileSyncRequest
from server.services.profile_service import sync_profile

router=APIRouter(prefix="/api/profile",tags=["Profile"])

@router.post("/sync",response_model=ProfileResponse)
async def sync_user_profile(data:ProfileSyncRequest, user_id:str=Depends(get_current_user_id),session:AsyncSession=Depends(get_session)):
    return await sync_profile(session=session,user_id=user_id,data=data)