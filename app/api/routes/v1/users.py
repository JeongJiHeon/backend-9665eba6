"""User management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.security import verify_password, get_password_hash
from app.db.session import get_db
from app.db.models import User, CalendarConnection
from app.schemas.user import UserResponse, UserUpdate, PasswordChange
from app.utils.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get current authenticated user information"
)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> UserResponse:
    """Get current user information.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        User information
    """
    # Check calendar connection
    result = await db.execute(
        select(CalendarConnection).where(
            CalendarConnection.user_id == current_user.id
        )
    )
    connection = result.scalar_one_or_none()
    
    response = UserResponse.model_validate(current_user)
    response.has_calendar_connected = connection is not None and connection.is_connected
    
    return response


@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current user",
    description="Update current authenticated user information"
)
async def update_current_user(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> UserResponse:
    """Update current user.
    
    Args:
        update_data: Update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated user information
        
    Raises:
        HTTPException: If email already exists
    """
    # Check if email is already taken
    if update_data.email and update_data.email != current_user.email:
        result = await db.execute(
            select(User).where(User.email == update_data.email)
        )
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already in use"
            )
    
    # Update user
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(current_user, field, value)
    
    await db.commit()
    await db.refresh(current_user)
    
    logger.info("user_updated", user_id=current_user.id)
    
    # Check calendar connection
    result = await db.execute(
        select(CalendarConnection).where(
            CalendarConnection.user_id == current_user.id
        )
    )
    connection = result.scalar_one_or_none()
    
    response = UserResponse.model_validate(current_user)
    response.has_calendar_connected = connection is not None and connection.is_connected
    
    return response


@router.post(
    "/me/password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Change password",
    description="Change current user's password"
)
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """Change user password.
    
    Args:
        password_data: Password change data
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If old password is incorrect
    """
    # Verify old password
    if not verify_password(password_data.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect password"
        )
    
    # Update password
    current_user.password_hash = get_password_hash(password_data.new_password)
    
    await db.commit()
    
    logger.info("password_changed", user_id=current_user.id)


@router.delete(
    "/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete account",
    description="Soft delete current user account"
)
async def delete_account(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """Delete user account (soft delete).
    
    Args:
        current_user: Current authenticated user
        db: Database session
    """
    current_user.is_active = False
    
    await db.commit()
    
    logger.info("user_deleted", user_id=current_user.id)
