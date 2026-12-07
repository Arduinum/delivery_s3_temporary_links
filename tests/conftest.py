from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
from pytest_mock import MockFixture


@pytest.fixture
def mock_session(mocker: MockFixture) -> AsyncMock:
    """Сессия mock для тестов"""

    session = AsyncMock()
    session.__aenter__.return_value = session

    session.add = mocker.MagicMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()

    return session


@pytest.fixture
def mock_s3_client() -> tuple[MagicMock, AsyncMock]:
    """Имитация S3-клиента с асинхронным контекстным менеджером."""

    s3_mock = AsyncMock()

    s3_context_mock = AsyncMock()
    s3_context_mock.__aenter__.return_value = s3_mock

    client_mock = MagicMock()
    client_mock.get_s3_client = AsyncMock(return_value=s3_context_mock)

    return client_mock, s3_mock


@pytest.fixture
def path_config(tmp_path: Path) -> Path:
    """Путь до конфига"""

    fake_data = """buckets:
    - name: test-bucket
      objects:
        - name: name-test1
          status: private
        - name: name-test2
          status: public"""

    path_config = tmp_path / "config.yml"
    path_config.write_text(fake_data, encoding="utf-8")

    return path_config


@pytest.fixture
def path_file(tmp_path: Path) -> Path:
    """Путь до файла"""

    file_path = tmp_path / "file.txt"
    file_path.write_bytes(b"test file text")

    return file_path
