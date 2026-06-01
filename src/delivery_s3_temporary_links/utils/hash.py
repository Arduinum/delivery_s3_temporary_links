import hashlib

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

from delivery_s3_temporary_links.core.logger import logger


logger.name = __name__


class PasswordContext:
    """Контекст паролей"""

    def __init__(self) -> None:
        self._hasher = PasswordHasher()

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            return self._hasher.verify(password_hash, password)
        except VerificationError:
            return False


pwd_context = PasswordContext()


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
