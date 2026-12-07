from fastapi import FastAPI
from starlette.middleware.trustedhost import TrustedHostMiddleware
from botocore.exceptions import BotoCoreError, ClientError, ParamValidationError
from typing import cast
from starlette.types import ExceptionHandler

from delivery_s3_temporary_links.core.settings import settings
from delivery_s3_temporary_links.routes.auth import auth_router
from delivery_s3_temporary_links.routes.links_s3 import file_s3_router
from delivery_s3_temporary_links.admin.admin import setup_admin
from delivery_s3_temporary_links.exeptions.s3 import (
    handle_client_error,
    handle_param_validation_error,
    handle_boto_core_error
)


app = FastAPI()

# Подключение роутеров
app.include_router(file_s3_router)
app.include_router(auth_router)

# Подключение middlewares
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.settings_app.get_domains
)

# Подключение админки
setup_admin(app=app)

# Подключение хендлеров ошибок
app.add_exception_handler(
    ClientError,
    cast(ExceptionHandler, handle_client_error)
)
app.add_exception_handler(
    ParamValidationError,
    cast(ExceptionHandler, handle_param_validation_error)
)
app.add_exception_handler(
    BotoCoreError,
    cast(ExceptionHandler, handle_boto_core_error)
)
