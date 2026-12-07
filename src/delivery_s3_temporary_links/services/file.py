from fastapi import HTTPException, status

from delivery_s3_temporary_links.database.cruds.bucket import get_objectkey_id_by_names
from delivery_s3_temporary_links.database.models.users import User
from delivery_s3_temporary_links.database.models.buckets import FileS3
from delivery_s3_temporary_links.database.cruds.file import get_file, update_file_status
from delivery_s3_temporary_links.database.cruds.file import (
    is_file_group_exist,
    is_user_project_file_exist,
    is_user_project_exist
)
from delivery_s3_temporary_links.core.settings import settings
from delivery_s3_temporary_links.enum.files import StatusFile
from delivery_s3_temporary_links.schemas.file import UploadFileS3Request


async def check_file_private_access(file: FileS3, user: User) -> None:
    """Проверяет доступ к приватному файлу"""

    if file.object_key.access_type != 'private':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='File is not private',
        )

    is_file_group = await is_file_group_exist(user=user, file_id=file.id)

    is_user_project = await is_user_project_file_exist(user=user, file_id=file.id)

    if file.owner_id != user.id and not (is_file_group and is_user_project):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Access denied'
        )


async def get_file_or_404(folder: str, name: str, file_hash: str | None=None) -> FileS3:
    """Вернёт модель с данными файла или 404"""

    file = await get_file(folder=folder, name=name, file_hash=file_hash)

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='File not found'
        )

    return file


def check_file_public_access(file: FileS3) -> None:
    """Проверяет доступ к публичному файлу"""

    if file.object_key.access_type != 'public':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='File is not public'
        )


def check_file(upload_file: UploadFileS3Request) -> None:
    """Проверяет файл на соответствие требованиям системы"""

    if upload_file.name is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='File is required'
        )

    if upload_file.size is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='File size is required',
        )

    if upload_file.content_type is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Content type is required',
        )

    for category_content in settings.settings_s3.black_list_category_content:
        if upload_file.content_type.startswith(f'{category_content}/'):
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f'Content category {category_content} is not allowed'
            )

    if upload_file.size > settings.settings_s3.max_file_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f'File size is bigger than {settings.settings_s3.max_file_size_bytes}'
        )


async def check_complete_upload_file(bucket_name: str, folder: str, status_code: int, file_id: int) -> None:
    """Проверяет завершение загрузки файла"""

    id_folder = await get_objectkey_id_by_names(bucket_name=bucket_name, object_name=folder)

    if not id_folder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Folder or Bucket not founded!'
        )

    if status_code != status.HTTP_200_OK:
        await update_file_status(status_file=StatusFile.FAILED, file_id=file_id)

        raise HTTPException(
            status_code=status_code,
            detail='File was not uploaded to s3!'
        )


async def check_user_add_file(user: User, group_id: int, project_id: int) -> None:
    """Проверяет может ли пользователь добавить файл в группу/проект"""

    is_user_project = await is_user_project_exist(user=user, project_id=project_id)

    if user.group_id != group_id or not is_user_project:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Action not permitted'
        )
