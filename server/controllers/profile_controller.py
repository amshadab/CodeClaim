from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.ext.asyncio import AsyncSession
from server.database import get_db
from server.dependencies.auth import get_current_user_id
from server.services.profile_service import (get_profile_by_user_id,update_profile)
from server.schemas.profile_schema import ProfileUpdate

router=APIRouter(prefix="/api/profile",
    tags=["Profile"])

@router.get("")
async def get_profile(user_id:str=Depends(get_current_user_id),db:AsyncSession=Depends(get_db)):
    profile=await get_profile_by_user_id(user_id,db)
    
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    return {
        "id": str(profile.id),
        "username": profile.username,
        "first_name": profile.first_name,
        "last_name": profile.last_name
    }

        
    
@router.put("")
async def edit_profile(
    profile_data: ProfileUpdate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    profile = await update_profile(user_id, profile_data, db)

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    return {
        "id": str(profile.id),
        "username": profile.username,
        "first_name": profile.first_name,
        "last_name": profile.last_name
    }