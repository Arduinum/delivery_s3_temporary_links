from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from datetime import datetime, timedelta, timezone
import jwt
from redis.exceptions import RedisError

from delivery_s3_temporary_links.auth.redis_client import get_redis_client_instance
from delivery_s3_temporary_links.core.settings import settings
from delivery_s3_temporary_links.core.logger import logger
from delivery_s3_temporary_links.database.models.users import User


logger.name = __name__

bearer = HTTPBearer(auto_error=False)


async def require_redis_token(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    """Проверит есть ли токен в редис и если есть вернёт его"""

    if creds is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Missing token')

    token = creds.credentials
    redis_obj = get_redis_client_instance()
    user_id = await redis_obj.redis_client.get(f'{settings.settings_redis.prefix}:token:{token}')

    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid token')

    return user_id


def create_access_token(email: str) -> str:
    """Создаёт токен для пользователя"""

    token = jwt.encode(
        {
            'sub': email,
            'exp': datetime.now(timezone.utc) + timedelta(seconds=settings.settings_redis.token_ttl_seconds)
        },
        settings.settings_app.secret.get_secret_value(),
        algorithm='HS256'
    )

    return token


async def set_access_token(user: User, token:str) -> None:
    """Сохраняет токен в Redis"""

    try:
        redis = get_redis_client_instance()
        await redis.redis_client.set(
            f'{settings.settings_redis.prefix}:token:{token}',
            str(user.id), ex=settings.settings_redis.token_ttl_seconds
        )
    except RedisError as err:
        text_err = f'Ошибка Redis: "{repr(err)}"'
        logger.error(text_err)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail='Error Server')

def verify_access_token(token: str) -> str:
    """Проверяет токен и возвращает email пользователя"""

    try:
        payload = jwt.decode(token, settings.settings_app.secret.get_secret_value(), algorithms=['HS256'])
        email = payload.get('sub')

        if email is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid token')
        return email
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token has expired')
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid token')
