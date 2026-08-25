from typer import Option, Typer
from asyncio import run
from fastapi import status

from delivery_s3_temporary_links.utils.read_yml import read_config
from delivery_s3_temporary_links.utils.hash import get_sha256_stream
from delivery_s3_temporary_links.services.bucket_run_crud import (
    run_crud_new_buckets,
    run_crud_new_objects_keys,
    run_crud_new_file
)
from delivery_s3_temporary_links.services.s3 import update_lifecycle_s3
from delivery_s3_temporary_links.core.logger import logger
from delivery_s3_temporary_links.core.settings import lifecycle_config


app_command = Typer()
logger.name = __name__


@app_command.command()
def create_buckets(path_seed: str = Option(...)) -> None:
    """Команда создания бакетов"""

    buckets_data = read_config(path_seed=path_seed)

    if buckets_data:
        run(run_crud_new_buckets(data=buckets_data))
    else:
        logger.error('Отсутствуют данные бакетов!')


@app_command.command()
def create_objectskeys(path_seed: str = Option(...)) -> None:
    """Команда создания объектов ключей"""

    buckets_data = read_config(path_seed=path_seed)

    if buckets_data:
        run(run_crud_new_objects_keys(data=buckets_data))
    else:
        logger.error('Отсутствуют данные бакетов!')


@app_command.command()
def create_file(path_file: str = Option(...), email: str = Option(...), bucket_name: str = Option(...),
    obj_name: str = Option(...)) -> None:
    """Команда создания файла"""

    file_hash = get_sha256_stream(path_file=path_file)

    if file_hash:
        run(run_crud_new_file(
            email=email,
            bucket_name=bucket_name,
            object_name=obj_name,
            path_file=path_file,
            file_hash=file_hash
        ))


@app_command.command()
def update_lifecycle(bucket_name: str = Option(...)) -> None:
    """Команда обновления жизненного цикла для файлов из бакета и папки."""

    lifecycle_data = next((bucket for bucket in lifecycle_config.buckets if bucket.name == bucket_name and bucket.rules), None)

    if lifecycle_data is None:
        logger.warning('Настройки жизненного цикла не найдены!')
        return

    lifecycle = run(update_lifecycle_s3(bucket_name=lifecycle_data.name, rules=lifecycle_data.rules))

    if lifecycle.get('status_code') == status.HTTP_200_OK:
        logger.info('Жизненный цикл для файлов из бакета успешно обновлён')
    else:
        logger.error('Не удалось обновить жизненный цикл для файлов из бакета')
