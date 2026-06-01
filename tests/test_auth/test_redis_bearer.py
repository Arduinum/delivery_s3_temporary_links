import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from delivery_s3_temporary_links.auth.redis_bearer import require_redis_token


@pytest.mark.asyncio
async def test_require_redis_token_returns_user_id_for_valid_token() -> None:
    """Тест возврата id пользователя при валидном токине"""

    redis_mock = MagicMock()
    redis_mock.redis_client.get = AsyncMock(return_value="123")

    creds = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="test-token"
    )

    with patch(
        "delivery_s3_temporary_links.auth.redis_bearer.get_redis_client_instance",
        return_value=redis_mock,
    ):
        user_id = await require_redis_token(creds=creds)

    assert user_id == "123"
    redis_mock.redis_client.get.assert_awaited_once()


@pytest.mark.asyncio
async def test_require_redis_token_raises_401_without_credentials() -> None:
    """Тест возврата статуса 401 без credentials"""

    with pytest.raises(HTTPException) as exc:
        await require_redis_token(creds=None)

    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_require_redis_token_raises_401_for_invalid_token() -> None:
    """Тест возврата статуса 401 для неверного токена"""

    redis_mock = MagicMock()
    redis_mock.redis_client.get = AsyncMock(return_value=None)

    creds = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="test-token"
    )

    with patch(
        "delivery_s3_temporary_links.auth.redis_bearer.get_redis_client_instance",
        return_value=redis_mock,
    ):
        with pytest.raises(HTTPException) as exc:
            await require_redis_token(creds=creds)

    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
