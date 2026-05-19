import yaml
from typing import Any

from delivery_s3_temporary_links.core.logger import logger


logger.name = __name__


def read_config(path_seed: str) -> dict[str, Any] | None:
    """Читает конфиг в формате yaml и возвращает данные в dict"""

    if not path_seed.endswith(('.yaml', '.yml')):
        logger.error(f'Файл {path_seed} должен быть формата: yaml, yml!')
        return None
    
    try:
        with open(file=path_seed, mode='r', encoding='utf-8') as file:
            return yaml.safe_load(file)
    except FileNotFoundError:
        logger.error(f'Конфиг {path_seed} не был найден!')
