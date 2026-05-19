from passlib.context import CryptContext
import hashlib

from delivery_s3_temporary_links.core.logger import logger


logger.name = __name__

pwd_context = CryptContext(
    schemes=['argon2'],
    deprecated='auto'
)


def hash_password(password: str) -> str:
    """Возвращает хеш пароля"""

    return pwd_context.hash(password)


def get_sha256_stream(path_file: str) -> str | None:
    """Вернёт хеш для файла (первые 8192 байт)"""

    try:
        with open(path_file, 'rb') as file:
            hasher = hashlib.sha256()
            
            for chunk in iter(lambda: file.read(8192), b''):
                hasher.update(chunk)
            
            return hasher.hexdigest()
    except FileNotFoundError:
        logger.error(f'Файл {path_file} не был найден!')
