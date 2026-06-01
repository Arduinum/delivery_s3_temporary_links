import hashlib
from pathlib import Path

from delivery_s3_temporary_links.utils.hash import (
    hash_password,
    get_sha256_stream,
    pwd_context,
)


def test_hash_password_can_be_verified() -> None:
    """Тест хеш пароля может быть верифицирован"""

    fake_passwd = "1212dd2"
    hash_passwd = hash_password(password=fake_passwd)

    assert pwd_context.verify(fake_passwd, hash_passwd)


def test_get_sha256_stream_returns_file_hash(path_file: Path) -> None:
    """Тест возврат хеш файла (успех)"""

    result = get_sha256_stream(path_file=str(path_file))
    hash_file = hashlib.sha256(b"test file text").hexdigest()

    assert result == hash_file


def test_get_sha256_stream_returns_none_for_missing_file(
    tmp_path: Path,
) -> None:
    """Тест возврат хеш файла (файл отсутствует)"""

    path_file = tmp_path / "file.txt"
    result = get_sha256_stream(path_file=str(path_file))

    assert result is None
