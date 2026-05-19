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
        return {'link': temporary_link, 'status_code': status.HTTP_200_OK}


async def create_bucket_s3(bucket_name: str) -> dict[str, int | str]:
    """Создаёт новый бакет в S3 и возвращает статус операции"""

    client_s3 = get_s3_client_instance()

    async with await client_s3.get_s3_client() as s3:
        try:
            # Проверяем существует ли бакет
            await s3.head_bucket(Bucket=bucket_name)

            return {
                'status_code': status.HTTP_200_OK,
                'detail': 'Bucket already exists'
            }

        except ClientError as err:
            error_code = err.response['Error']['Code']

            # Бакета нет -> создаём
            if error_code in ('404', 'NoSuchBucket'):
                try:
                    await s3.create_bucket(Bucket=bucket_name)

                    return {
                        'status_code': status.HTTP_201_CREATED,
                        'detail': 'Bucket created successfully'
                    }

                except ClientError as err:
                    logger.error(err.response)
                    return {
                        'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
                        'detail': 'Failed create bucket'
                    }

            # Бакет существует, но нет доступа
            if error_code == '403':
                return {
                    'status_code': status.HTTP_403_FORBIDDEN,
                    'detail': 'Bucket exists but access denied'
                }

            # Остальные ошибки
            logger.error(err.response)
            return {
                'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'detail': 'S3 error'
            }


async def create_file_s3(bucket_name: str, key: str, path_file: str) -> dict[str, int | str]:
    """Создаёт новый файл в S3 и возвращает статус операции"""

    client_s3 = get_s3_client_instance()

    async with await client_s3.get_s3_client() as s3:
        try:
            # Создаём новый файл (если нет ключа создаст автоматически)
            await s3.upload_file(
                Filename=path_file,
                Bucket=bucket_name,
                Key=key
            )

            return {
                'status_code': status.HTTP_201_CREATED,
                'detail': 'Key created successfully'
            }

        except ClientError as err:
            error_code = err.response['Error']['Code']

            # Если нет бакета
            if error_code == 'NoSuchBucket':
                return {
                    'status_code': status.HTTP_404_NOT_FOUND,
                    'detail': 'Bucket not found'
                }

            # Есть бакет, но нет доступа
            if error_code == '403':
                return {
                    'status_code': status.HTTP_403_FORBIDDEN,
                    'detail': 'Access denied'
                }

            # Остальные ошибки
            return {
                'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
                'detail': 'S3 error'
            }
