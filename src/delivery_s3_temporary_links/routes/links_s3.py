from fastapi import APIRouter, Depends, status, HTTPException
from uuid import UUID

from delivery_s3_temporary_links.auth.redis_bearer import require_redis_token
from delivery_s3_temporary_links.core.settings import settings
from delivery_s3_temporary_links.database.cruds.file import get_file, new_file, update_file_status
from delivery_s3_temporary_links.database.cruds.user import get_user_by_id
from delivery_s3_temporary_links.database.cruds.bucket import get_objectkey_id_by_names
from delivery_s3_temporary_links.services.s3 import get_temporary_link, get_upload_s3_link
from delivery_s3_temporary_links.services.file import (
    check_file_private_access,
    get_file_or_404,
    check_file_public_access,
    check_file,
    check_complete_upload_file
)
from delivery_s3_temporary_links.schemas.file import UploadFileS3Request, UpdateStatusFileRequest
from delivery_s3_temporary_links.schemas.bucket import FilesS3 as FileS3Schima
from delivery_s3_temporary_links.enum.files import StatusFile


file_s3_router = APIRouter(prefix='/files_s3', tags=['files_s3'])


@file_s3_router.get('/{bucket_name}/private/{folder}/{name}', status_code=status.HTTP_200_OK)
async def get_file_secret_link(bucket_name: str, folder: str, name: str, user_id: str = Depends(require_redis_token)):
    file = await get_file_or_404(folder=folder, name=name)
    user = await get_user_by_id(user_id=UUID(user_id))

    if user:
        await check_file_private_access(file=file, user=user)

        return await get_temporary_link(
            bucket_name=bucket_name,
            key=f'{folder}/{name}',
            expires_in=settings.settings_s3.expires_in
        )


@file_s3_router.get('/{bucket_name}/public/{folder}/{name}', status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_redis_token)])
async def get_file_public_link(bucket_name: str, folder: str, name: str):
    """Ручка для получения ссылки на публичный файл"""

    file = await get_file_or_404(folder=folder, name=name)

    check_file_public_access(file=file)

    return await get_temporary_link(
        bucket_name=bucket_name,
        key=f'{folder}/{name}',
        expires_in=settings.settings_s3.expires_in
    )


@file_s3_router.post('/{bucket_name}/{folder}/uploads', status_code=status.HTTP_201_CREATED)
async def prepare_file_upload(
    request: UploadFileS3Request,
    bucket_name: str,
    folder: str,
    user_id: str = Depends(require_redis_token)
):
    """Ручка для получения ссылки для загрузки файла в s3 и его
    подготовки к загрузке"""

    id_folder = await get_objectkey_id_by_names(bucket_name=bucket_name, object_name=folder)

    if not id_folder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Bucket or folder not exists!'
        )

    check_file(upload_file=request)
    file = await get_file(folder=folder, name=request.name, file_hash=request.file_hash)

    if not file:
        new_file_info = await new_file(FileS3Schima(
            owner_id=user_id,
            object_key_id=id_folder,
            file_hash=request.file_hash,
            name=request.name,
            status_file=StatusFile.PENDING
        ))

        upload_link_data = await get_upload_s3_link(
            bucket_name=bucket_name,
            key=f'{folder}/{request.name}',
            expires_in=settings.settings_s3.expires_in
        )

        if not new_file_info or not upload_link_data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail='Failed to create file upload data.',
            )

        upload_link_data['file_id'] = new_file_info.id

        return upload_link_data

    if file:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='File already exists!'
        )


@file_s3_router.put('/{bucket_name}/{folder}/uploads/{file_id}/complete', status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_redis_token)])
async def complete_upload_file(request: UpdateStatusFileRequest, bucket_name: str, folder: str, file_id: int):
    """Ручка для подтверждения загрузки файла в s3"""

    await check_complete_upload_file(
        bucket_name=bucket_name,
        folder=folder,
        status_code=request.status_code,
        file_id=file_id
    )

    update_file = await update_file_status(status_file=StatusFile.ACTIVE, file_id=file_id)

    if not update_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='File not found!'
        )
