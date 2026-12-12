
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from server.database import get_db
from server.dependencies.auth import get_current_user_id
from server.schemas.profile_schema import (
    ProfileUpdate,
    ProfileResponse
)
from server.services.profile_service import (
    get_profile_by_user_id,
    update_profile
)
from server.exceptions.profile_exception import (
    ProfileNotFoundError,
    UsernameAlreadyTakenError,
    InvalidUserIdError
)


router = APIRouter(
    prefix="/api/profile",
    tags=["Profile"]
)


@router.get("", response_model=ProfileResponse)
async def get_profile(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    try:
        profile = await get_profile_by_user_id(user_id, db)
        return profile

    except ProfileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except InvalidUserIdError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error)
        )


@router.put("", response_model=ProfileResponse)
async def edit_profile(
    profile_data: ProfileUpdate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    try:
        profile = await update_profile(user_id, profile_data, db)
        return profile

    except ProfileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except UsernameAlreadyTakenError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

    except InvalidUserIdError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error)
        )
