from functools import lru_cache
from typing import AsyncContextManager

import aioboto3
from aiobotocore.client import AioBaseClient

from delivery_s3_temporary_links.core.settings import settings


class ClientS3:
    """Класс для управления подключением к S3 (async)."""

    def __init__(self) -> None:
        self._session = aioboto3.Session()

        self._config = {
            'service_name': 's3',
            'endpoint_url': str(settings.settings_s3.s3_endpoint),
            'aws_access_key_id': settings.settings_s3.access_key.get_secret_value(),
            'aws_secret_access_key': settings.settings_s3.secret_key.get_secret_value(),
            'verify': settings.settings_s3.sert_path_s3,
        }

    async def get_s3_client(self) -> AsyncContextManager[AioBaseClient]:
        """Асинхронный контекстный клиент S3"""

        return self._session.client(**self._config)


@lru_cache(maxsize=1)
def get_s3_client_instance() -> ClientS3:
    """Возвращает один и тот же объект ClientS3"""

    return ClientS3()
