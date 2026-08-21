from fastapi import status
from botocore.exceptions import ClientError

from delivery_s3_temporary_links.s3.client import get_s3_client_instance
from delivery_s3_temporary_links.core.logger import logger


logger.name = __name__


async def get_temporary_link(bucket_name: str, key: str, expires_in: int) -> dict[str , int | str]:
    """Получает временную ссылку для GET запроса на файл"""

    client_s3 = get_s3_client_instance()

    async with await client_s3.get_s3_client() as s3:
        temporary_link = await s3.generate_presigned_url(
            Params={'Bucket': bucket_name, 'Key': key},
            ClientMethod='get_object',
            HttpMethod='GET',
            ExpiresIn=expires_in
        )
        return {'link': temporary_link}


async def get_upload_s3_link(bucket_name: str, key: str, expires_in: int) -> dict[str , int | str]:
    """Получает временную ссылку для загрузки файла"""

    client_s3 = get_s3_client_instance()

    async with await client_s3.get_s3_client() as s3:
        upload_link = await s3.generate_presigned_url(
            Params={'Bucket': bucket_name, 'Key': key},
            ClientMethod='put_object',
            HttpMethod='PUT',
            ExpiresIn=expires_in
        )
        return {'link': upload_link}


async def create_bucket_s3(bucket_name: str) -> dict[str, int | str]:
    """Создаёт новый бакет в S3 и возвращает статус операции."""

    client_s3 = get_s3_client_instance()

    async with await client_s3.get_s3_client() as s3:
        try:
            await s3.head_bucket(Bucket=bucket_name)

            return {
                'status_code': status.HTTP_200_OK,
                'detail': 'Bucket already exists',
            }

        except ClientError as err:
            error_code = err.response['Error']['Code']

            if error_code in {'404', 'NoSuchBucket'}:
                await s3.create_bucket(Bucket=bucket_name)

                return {
                    'status_code': status.HTTP_201_CREATED,
                    'detail': 'Bucket created successfully',
                }

            raise


async def create_file_s3(bucket_name: str, key: str, path_file: str) -> dict[str, int | str]:
    """Создаёт новый файл в S3 и возвращает статус операции."""

    client_s3 = get_s3_client_instance()

    async with await client_s3.get_s3_client() as s3:
        await s3.upload_file(
            Filename=path_file,
            Bucket=bucket_name,
            Key=key,
        )

        return {
            'status_code': status.HTTP_201_CREATED,
            'detail': 'File created successfully',
        }
