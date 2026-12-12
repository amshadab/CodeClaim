from uuid import UUID
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from server.models import Profile
from server.schemas.profile_schema import ProfileUpdate
from server.exceptions.profile_exception import (
    ProfileNotFoundError,
    UsernameAlreadyTakenError,
    InvalidUserIdError
)

def validate_user_id(user_id: str) -> UUID:
    try:
        return UUID(user_id)
    except (ValueError, TypeError, AttributeError):
        raise InvalidUserIdError("Invalid user ID.")

async def get_profile_by_user_id( user_id: str,
    db: AsyncSession):
    user_uuid=validate_user_id(user_id)
    result = await db.execute(select(Profile).where(Profile.id==user_uuid))
    profile=result.scalar_one_or_none()
    
    if profile is None:
        raise ProfileNotFoundError("Your profile was not found.")
    
    return profile

async def update_profile(user_id:str,profile_data:ProfileUpdate,db:AsyncSession):
    user_uuid=validate_user_id(user_id)
    result = await db.execute(
        select(Profile).where(Profile.id==user_uuid)
    )
    profile = result.scalar_one_or_none()
    if profile is None:
        raise ProfileNotFoundError("Your profile was not found.")
    result= await db.execute(
        select(Profile.id).where(
            Profile.username==profile_data.username,
            Profile.id!=user_uuid
        )
    )
    existing_user = result.scalar_one_or_none()
    if existing_user is not None:
        raise UsernameAlreadyTakenError(
            "This username is already taken. Please choose another username."
        )
    profile.username = profile_data.username
    profile.first_name = profile_data.first_name
    profile.last_name = profile_data.last_name

    try:
        await db.commit()
        await db.refresh(profile)

    except IntegrityError as error:
        await db.rollback()

        # Handle a duplicate username if another request
        # claimed it between our check and database commit.
        original_error = error.orig
        diagnostic = getattr(original_error, "diag", None)
        constraint_name = getattr(diagnostic, "constraint_name", None)

        if constraint_name == "profiles_username_key":
            raise UsernameAlreadyTakenError(
                "This username is already taken. Please choose another username."
            ) from error

        raise

    return profile

