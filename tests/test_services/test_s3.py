import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from botocore.exceptions import ClientError
from fastapi import status

from delivery_s3_temporary_links.services.s3 import (
    get_temporary_link,
    create_bucket_s3,
    create_file_s3,
)


@pytest.mark.asyncio
async def test_get_temporary_link_success(
    mock_s3_client: tuple[MagicMock, AsyncMock],
) -> None:
    """Тест получения ссылки для s3 (успех)"""

    client_mock, s3_mock = mock_s3_client
    s3_mock.generate_presigned_url.return_value = "https://test-link"

    with patch(
        "delivery_s3_temporary_links.services.s3.get_s3_client_instance",
        return_value=client_mock,
    ):
        result = await get_temporary_link(
            bucket_name="test-bucket", key="folder/file.txt", expires_in=3600
        )

    assert result == {
        "link": "https://test-link",
        "status_code": status.HTTP_200_OK,
    }

    s3_mock.generate_presigned_url.assert_awaited_once_with(
        Params={"Bucket": "test-bucket", "Key": "folder/file.txt"},
        ClientMethod="get_object",
        HttpMethod="GET",
        ExpiresIn=3600,
    )


@pytest.mark.asyncio
async def test_create_bucket_s3_returns_ok_if_bucket_exists(
    mock_s3_client: tuple[MagicMock, AsyncMock],
) -> None:
    """Тест создания бакета (если бакет существует)"""

    client_mock, s3_mock = mock_s3_client
    s3_mock.head_bucket = AsyncMock(return_value=None)

    with patch(
        "delivery_s3_temporary_links.services.s3.get_s3_client_instance",
        return_value=client_mock,
    ):
        result = await create_bucket_s3(bucket_name="test-bucket")

    assert result.get("status_code") == status.HTTP_200_OK
    assert result.get("detail") == "Bucket already exists"


@pytest.mark.asyncio
async def test_create_bucket_s3_creates_bucket_if_not_exists(
    mock_s3_client: tuple[MagicMock, AsyncMock],
) -> None:
    """Тест создания бакета (если бакета не существует)"""

    client_mock, s3_mock = mock_s3_client

    s3_mock.head_bucket = AsyncMock(
        side_effect=ClientError(
            error_response={"Error": {"Code": "404", "Message": "Not Found"}},
            operation_name="HeadBucket",
        )
    )
    s3_mock.create_bucket = AsyncMock(return_value=None)

    with patch(
        "delivery_s3_temporary_links.services.s3.get_s3_client_instance",
        return_value=client_mock,
    ):
        result = await create_bucket_s3(bucket_name="test-bucket")

    assert result.get("status_code") == status.HTTP_201_CREATED
    assert result.get("detail") == "Bucket created successfully"

    s3_mock.head_bucket.assert_awaited_once_with(Bucket="test-bucket")
    s3_mock.create_bucket.assert_awaited_once_with(Bucket="test-bucket")


@pytest.mark.asyncio
async def test_create_file_s3_success(
    mock_s3_client: tuple[MagicMock, AsyncMock],
) -> None:
    """Тест создание файла (успех)"""

    client_mock, s3_mock = mock_s3_client
    s3_mock.upload_file = AsyncMock(return_value=None)

    with patch(
        "delivery_s3_temporary_links.services.s3.get_s3_client_instance",
        return_value=client_mock,
    ):
        result = await create_file_s3(
            bucket_name="test-bucket",
            path_file="shared/file.txt",
            key="folder-test/file.txt",
        )

    assert result.get("status_code") == status.HTTP_201_CREATED
    assert result.get("detail") == "File created successfully"
    s3_mock.upload_file.assert_awaited_once_with(
        Filename="shared/file.txt",
        Bucket="test-bucket",
        Key="folder-test/file.txt",
    )


@pytest.mark.asyncio
async def test_create_file_s3_returns_404_if_bucket_not_found(
    mock_s3_client: tuple[MagicMock, AsyncMock],
) -> None:
    """Тест создание файла (если бакет не найден)"""

    client_mock, s3_mock = mock_s3_client
    s3_mock.upload_file = AsyncMock(
        side_effect=ClientError(
            error_response={
                "Error": {"Code": "NoSuchBucket", "Message": "Not Found"}
            },
            operation_name="UploadFile",
        )
    )

    with patch(
        "delivery_s3_temporary_links.services.s3.get_s3_client_instance",
        return_value=client_mock,
    ):
        result = await create_file_s3(
            bucket_name="test-bucket",
            path_file="shared/file.txt",
            key="folder-test/file.txt",
        )

    assert result.get("status_code") == status.HTTP_404_NOT_FOUND
    assert result.get("detail") == "Bucket not found"
