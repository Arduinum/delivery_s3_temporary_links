from fastapi import APIRouter, Depends, HTTPException, status

from delivery_s3_temporary_links.auth.redis_bearer import require_redis_token
from delivery_s3_temporary_links.core.settings import settings
from delivery_s3_temporary_links.database.cruds.bucket import get_file_by_name
from delivery_s3_temporary_links.dependency.errors import handle_exceptions_s3
from delivery_s3_temporary_links.services.s3 import get_temporary_link

file_s3_router = APIRouter(prefix='/files_s3', tags=['files_s3'])


@file_s3_router.get('/{bucket_name}/private/{folder}/{name}', status_code=status.HTTP_200_OK,
    dependencies=[Depends(handle_exceptions_s3), Depends(require_redis_token)]
)
async def get_file_secret_link(bucket_name: str, folder: str, name: str, user_id: str = Depends(require_redis_token)):
    file = await get_file_by_name(name=name)

    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='File not found')

    if str(file.owner_id) != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Access denied')

    if file.object_key.access_type != 'private':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='File is not private')

    return await get_temporary_link(
        bucket_name=bucket_name,
        key=f'{folder}/{name}',
        expires_in=settings.settings_s3.expires_in
    )


@file_s3_router.get('/{bucket_name}/public/{folder}/{name}', status_code=status.HTTP_200_OK,
    dependencies=[Depends(handle_exceptions_s3), Depends(require_redis_token)])
async def get_file_public_link(bucket_name: str, folder: str, name: str):
    """Ручка для получения ссылки на публичный файл"""

    file = await get_file_by_name(name=name)

    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='File not found')

    if file.object_key.access_type != 'public':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='File is not public')

    return await get_temporary_link(
        bucket_name=bucket_name,
        key=f'{folder}/{name}',
        expires_in=settings.settings_s3.expires_in
    )
