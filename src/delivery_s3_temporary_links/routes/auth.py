from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, HTTPException, status
from redis.exceptions import RedisError

from delivery_s3_temporary_links.auth.redis_client import get_redis_client_instance
from delivery_s3_temporary_links.core.logger import logger
from delivery_s3_temporary_links.core.settings import settings
from delivery_s3_temporary_links.database.cruds.user import get_user_by_email
from delivery_s3_temporary_links.utils.hash import pwd_context

logger.name = __name__

auth_router = APIRouter(prefix='/auth', tags=['auth'])


@auth_router.post('/login')
async def login(email: str, password: str):
    """Логинит юзера в систему"""

    user = await get_user_by_email(email=email)

    if user is None:
        raise HTTPException(status_code=401, detail='Invalid credentials')

    if not pwd_context.verify(password, user.passwd_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')

    token = jwt.encode(
        {
            'sub': email,
            'exp': datetime.now(timezone.utc) + timedelta(seconds=settings.settings_redis.token_ttl_seconds)
        },
        settings.settings_app.secret.get_secret_value(),
        algorithm='HS256'
    )

    try:
        redis = get_redis_client_instance()
        await redis.redis_client.set(f'{settings.settings_redis.prefix}:token:{token}', str(user.id), ex=settings.settings_redis.token_ttl_seconds)
    except RedisError as err:
        text_err = f'Ошибка Redis: "{repr(err)}"'
        logger.error(text_err)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail='Error Server')

    return {'access_token': token}
