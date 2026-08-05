from fastapi import APIRouter

from delivery_s3_temporary_links.core.logger import logger
from delivery_s3_temporary_links.auth.redis_bearer import create_access_token, set_access_token
from delivery_s3_temporary_links.auth.servises import authenticate_user


logger.name = __name__

auth_router = APIRouter(prefix='/auth', tags=['auth'])


@auth_router.post('/login')
async def login(email: str, password: str):
    """Логинит юзера в систему"""

    user = await authenticate_user(email=email, password=password)

    token = create_access_token(email=email)
    await set_access_token(user=user, token=token)

    return {'access_token': token}
