# ruff: noqa: E402

from typing import Any

from delivery_s3_temporary_links.core.patches import apply_patches
from delivery_s3_temporary_links.enum.files import StatusFile

apply_patches()

from fastapi import status

from delivery_s3_temporary_links.database.cruds.bucket import (
    new_bucket,
    get_bucket_by_name,
    new_objectkey,
    get_objectkey_id_by_names
)
from delivery_s3_temporary_links.database.cruds.file import new_file
from delivery_s3_temporary_links.services.s3 import create_bucket_s3, create_file_s3
from delivery_s3_temporary_links.database.cruds.user import get_user_by_email
from delivery_s3_temporary_links.schemas.bucket import (
    Bucket as BucketSchima,
    ObjectKey as ObjectKeySchima,
    FilesS3 as FileS3Schima
)
from delivery_s3_temporary_links.core.logger import logger


logger.name = __name__


async def run_crud_new_buckets(data: dict[str, list[dict]]) -> None:
    """Запускает несколько crud по созданию бакета асинхронно"""

    for bucket_data in data.get('buckets', []):
        bucket_name = bucket_data.get('name')

        if bucket_name:
            new_bucket_s3 = await create_bucket_s3(bucket_name=bucket_name)

            if new_bucket_s3.get('status_code') in (status.HTTP_200_OK, status.HTTP_201_CREATED):
                bucket = BucketSchima(name=bucket_name, is_active=True)

                await new_bucket(data=bucket)
            else:
                logger.error(new_bucket_s3.get('detail'))


async def run_crud_new_objects_keys(data: dict[str, Any]) -> None:
    """Запускает несколько crud по созданию ключей объекта асинхронно"""

    objects = []

    for bucket_data in data.get('buckets', []):
        obj_bucket = await get_bucket_by_name(bucket_data.get('name'))

        if obj_bucket:
            result =  [
                ObjectKeySchima(
                    name=obj.get('name'),
                    bucket_id=obj_bucket.id,
                    is_active=True,
                    access_type=obj.get('status')
                )
                for obj in bucket_data.get('objects')
            ]
            objects += result

    for obj in objects:
        await new_objectkey(data=obj)


async def run_crud_new_file(path_file: str, file_hash: str, email: str, bucket_name: str, object_name: str) -> None:
    """Запускает crud операцию для создания файла"""

    owner = await get_user_by_email(email=email)
    object_key_id = await get_objectkey_id_by_names(bucket_name, object_name=object_name)

    if owner:
        if owner.id and object_key_id:
            file_name = path_file.split('/')[-1]
            new_file_s3 = await create_file_s3(
                bucket_name=bucket_name,
                key=f'{object_name}/{file_name}',
                path_file=path_file
            )

            if new_file_s3.get('status_code') in (status.HTTP_200_OK, status.HTTP_201_CREATED):
                file = FileS3Schima(
                    owner_id=owner.id,
                    object_key_id=object_key_id,
                    file_hash=file_hash,
                    name=file_name,
                    status_file=StatusFile.ACTIVE
                )

                await new_file(data=file)
            else:
                logger.error(new_file_s3.get('detail'))
