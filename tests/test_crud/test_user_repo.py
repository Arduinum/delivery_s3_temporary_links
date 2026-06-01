import pytest
from pytest_mock import MockFixture
from unittest.mock import AsyncMock, patch, MagicMock
from delivery_s3_temporary_links.database.cruds.user import (
    get_user_by_email,
    get_user_id_by_email,
    new_user,
)
from delivery_s3_temporary_links.database.models import User
import uuid


@pytest.mark.asyncio
async def test_get_user_by_email(
    mock_session: AsyncMock, mocker: MockFixture
) -> None:
    """Тест получения пользователя по email"""

    mock_user = User(id=uuid.uuid4(), email="test@example.com")
    mock_result = mocker.Mock()
    mock_result.scalar_one_or_none.return_value = mock_user
    mock_session.execute.return_value = mock_result

    with patch(
        "delivery_s3_temporary_links.database.cruds.user.get_session",
        return_value=mock_session,
    ):
        user = await get_user_by_email("test@example.com")
        assert user is not None
        assert user.email == "test@example.com"
        mock_session.execute.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_user_by_email_not_found(
    mock_session: AsyncMock, mocker: MockFixture
) -> None:
    """Тест получения пользователя по email (ситуация не найден)"""

    mock_result = mocker.Mock()
    mock_result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = mock_result

    with patch(
        "delivery_s3_temporary_links.database.cruds.user.get_session",
        return_value=mock_session,
    ):
        user = await get_user_by_email("test@example.com")
        assert user is None


@pytest.mark.asyncio
async def test_get_user_id_by_email(
    mock_session: AsyncMock, mocker: MockFixture
) -> None:
    """Тест получения id пользователя по email"""

    user_id = uuid.uuid4()
    mock_user = MagicMock()
    mock_user.id = user_id

    mock_result = mocker.Mock()
    mock_result.scalar_one_or_none.return_value = mock_user
    mock_session.execute.return_value = mock_result

    with patch(
        "delivery_s3_temporary_links.database.cruds.user.get_session",
        return_value=mock_session,
    ):
        result_id = await get_user_id_by_email("test@example.com")
        assert result_id == user_id


@pytest.mark.asyncio
async def test_new_user_success(mock_session: AsyncMock) -> None:
    """Тест создание нового пользователя успешно"""

    mock_data = MagicMock()
    mock_data.email = "test@example.com"
    mock_data.passwd_hash.get_secret_value.return_value = "hashed_pass"
    mock_data.model_dump.return_value = {"email": "test@example.com"}

    with patch(
        "delivery_s3_temporary_links.database.cruds.user.get_session",
        return_value=mock_session,
    ):
        user = await new_user(mock_data)

        mock_session.add.assert_called_once()
        mock_session.commit.assert_awaited_once()
        assert user.email == "test@example.com"
