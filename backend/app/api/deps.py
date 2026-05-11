from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.jwt import get_current_user
from app.core.database import get_db
from app.models.user import User


async def require_user(
    current_user: User = Depends(get_current_user),
) -> User:
    return current_user
