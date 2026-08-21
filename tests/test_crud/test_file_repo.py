import uuid

import pytest
from pytest_mock import MockFixture
from unittest.mock import AsyncMock, patch, MagicMock
from delivery_s3_temporary_links.database.cruds.bucket import (
    new_bucket,
    get_bucket_by_name,
    new_objectkey,
    get_objectkey_id_by_names
)
from delivery_s3_temporary_links.database.cruds.file import new_file, get_file
from delivery_s3_temporary_links.database.models import (
    Bucket,
    ObjectKey,
    FileS3
)


@pytest.mark.asyncio
async def test_new_bucket_success(mock_session: AsyncMock) -> None:
    """Тест создание нового бакета (успешно)"""

    mock_data = MagicMock()
    mock_data.model_dump.return_value = {"name": "test-bucket"}

    with patch(
        "delivery_s3_temporary_links.database.cruds.bucket.get_session",
        return_value=mock_session,
    ):
        bucket = await new_bucket(mock_data)

        mock_session.add.assert_called_once()
        mock_session.commit.assert_awaited_once()
        assert bucket.name == "test-bucket"


@pytest.mark.asyncio
async def test_new_objectkey_success(mock_session: AsyncMock) -> None:
    """Тест создание нового объекта (успешно)"""

    mock_data = MagicMock()
    mock_data.model_dump.return_value = {
        "name": "test-objectkey",
        "bucket_id": 1,
        "access_type": "public",
    }

    with patch(
        "delivery_s3_temporary_links.database.cruds.bucket.get_session",
        return_value=mock_session,
    ):
        objectkey = await new_objectkey(mock_data)
        assert objectkey is not None

        mock_session.add.assert_called_once()
        mock_session.commit.assert_awaited_once()
        assert (
            objectkey.name == "test-objectkey"
            and objectkey.bucket_id == 1
            and objectkey.access_type == "public"
        )


@pytest.mark.asyncio
async def test_get_bucket_by_name_found(
    mock_session: AsyncMock, mocker: MockFixture
) -> None:
    """Тест получения бакета по названию"""

    mock_bucket = Bucket(name="test-bucket")
    mock_result = mocker.Mock()
    mock_result.scalar_one_or_none.return_value = mock_bucket
    mock_session.execute.return_value = mock_result

    with patch(
        "delivery_s3_temporary_links.database.cruds.bucket.get_session",
        return_value=mock_session,
    ):
        bucket = await get_bucket_by_name("test-bucket")
        assert bucket is not None
        assert bucket.name == "test-bucket"


@pytest.mark.asyncio
async def test_get_objectkey_id_by_names(
    mock_session: AsyncMock, mocker: MockFixture
) -> None:
    """Тест получения id объекта по именам"""

    objectkey_id = int()
    mock_objectkey = MagicMock()
    mock_objectkey.id = objectkey_id

    mock_result = mocker.Mock()
    mock_result.scalar_one_or_none.return_value = mock_objectkey
    mock_session.execute.return_value = mock_result

    with patch(
        "delivery_s3_temporary_links.database.cruds.bucket.get_session",
        return_value=mock_session,
    ):
        result_id = await get_objectkey_id_by_names(
            bucket_name="test-bucket", object_name="test-objectkey"
        )

        assert result_id == objectkey_id


@pytest.mark.asyncio
async def test_new_file_success(mock_session: AsyncMock) -> None:
    """Тест создание нового файла (успешно)"""

    owner_id = uuid.uuid4()
    object_key = ObjectKey(id=1, name="test")

    mock_data = MagicMock()

    mock_data.model_dump.return_value = {
        "name": "test-file",
        "object_key_id": 1,
        "owner_id": owner_id,
        "object_key": object_key,
    }

    with patch(
        "delivery_s3_temporary_links.database.cruds.bucket.get_session",
        return_value=mock_session,
    ):
        file = await new_file(mock_data)
        assert file is not None

        mock_session.add.assert_called_once()
        mock_session.commit.assert_awaited_once()
        assert (
            file.name == "test-file"
            and file.object_key_id == 1
            and file.owner_id == owner_id
        )


@pytest.mark.asyncio
async def test_get_file_by_name(
    mock_session: AsyncMock, mocker: MockFixture
) -> None:
    """Тест получения файла по имени"""

    owner_id = uuid.uuid4()
    object_key = ObjectKey(id=1, name="test")
    mock_file = FileS3(
        owner_id=owner_id,
        object_key_id=1,
        object_key=object_key,
        name="test-name",
    )

    mock_result = mocker.Mock()
    mock_result.scalar_one_or_none.return_value = mock_file
    mock_session.execute.return_value = mock_result

    with patch(
        "delivery_s3_temporary_links.database.cruds.bucket.get_session",
        return_value=mock_session,
    ):
        file = await get_file(folder=object_key.name, name="test-name", file_hash=None)
        assert file is not None
        assert file.name == "test-name"
        mock_session.execute.assert_awaited_once()
