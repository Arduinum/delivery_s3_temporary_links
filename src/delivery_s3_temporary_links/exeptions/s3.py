from fastapi import Request, status
from botocore.exceptions import BotoCoreError, ClientError, ParamValidationError
from fastapi.responses import JSONResponse


async def handle_client_error(request: Request, exc: ClientError,) -> JSONResponse:
    """Обрабатывает ошибки S3-клиента"""

    code = exc.response.get('Error', {}).get('Code', '')
    http = exc.response.get('ResponseMetadata', {}).get('HTTPStatusCode')

    if code in {'NoSuchKey', 'NotFound', 'NoSuchBucket'} or http == 404:
        status_code = 404
        detail = 'File or bucket or folder not found'

    elif code in {'AccessDenied', 'Forbidden'} or http == 403:
        status_code = 403
        detail = 'Access denied'

    else:
        status_code = 500
        detail = f'S3 error: {code or "Unknown"}'

    return JSONResponse(
        status_code=status_code,
        content={'detail': detail}
    )


async def handle_param_validation_error(request: Request, exc: ParamValidationError) -> JSONResponse:
    """Обрабатывает ошибки валидации параметров S3"""

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={'detail': 'Invalid parameters'}
    )


async def handle_boto_core_error(request: Request, exc: BotoCoreError) -> JSONResponse:
    """Обрабатывает общие ошибки aioboto3"""

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={'detail': 'Internal server error'},
    )
