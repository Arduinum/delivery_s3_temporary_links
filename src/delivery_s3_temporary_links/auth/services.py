from fastapi import HTTPException, status

from delivery_s3_temporary_links.database.cruds.user import get_user_by_email
from delivery_s3_temporary_links.database.models.users import User
from delivery_s3_temporary_links.utils.hash import pwd_context


async def authenticate_user(email, password) -> User:
    """Аутентифицирует пользователя по email и password"""

    user = await get_user_by_email(email=email)

    if user is None or not pwd_context.verify(password, user.passwd_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')

    return user


async def authenticate_admin(email, password) -> User:
    """Аутентифицирует администратора по email и password"""

    user = await authenticate_user(email=email, password=password)

    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Insufficient permissions')

    return user
