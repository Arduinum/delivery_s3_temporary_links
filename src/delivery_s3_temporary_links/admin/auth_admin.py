from sqladmin.authentication import AuthenticationBackend
from fastapi import HTTPException

from delivery_s3_temporary_links.auth.redis_bearer import create_access_token, verify_access_token
from delivery_s3_temporary_links.auth.servises import authenticate_admin


class AdminAuth(AuthenticationBackend):
    """Класс для аутентификации в админке SQLAdmin."""

    async def login(self, request) -> bool:
        """Метод для обработки логина пользователя."""

        form = await request.form()

        email = form.get('username')
        password = form.get('password')

        try:
            await authenticate_admin(email=email, password=password)
            token = create_access_token(email=email)
        except HTTPException:
            return False

        request.session.update({'token': token})

        return True

    async def logout(self, request) -> bool:
        """Метод для обработки выхода пользователя."""

        request.session.clear()
        return True

    async def authenticate(self, request) -> bool:
        """Метод для аутентификации пользователя."""

        token = request.session.get('token')

        if not token:
            return False

        try:
            verify_access_token(token=token)
            return True
        except HTTPException:
            return False
