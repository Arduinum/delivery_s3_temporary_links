import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from delivery_s3_temporary_links.core.logger import logger
from delivery_s3_temporary_links.database.models import User
from delivery_s3_temporary_links.database.session import get_db
from delivery_s3_temporary_links.schemas.user import User as UserSchima

logger.name = __name__


async def new_user(data: UserSchima) -> User:
    """Crud для создания нового пользователя"""

    passwd_hash = data.passwd_hash.get_secret_value()
    data_dict = data.model_dump()
    data_dict['passwd_hash'] = passwd_hash
    user = User(**data_dict)

    async with get_db().session_factory() as session:
        session.add(user)
        try:
            await session.commit()
            await session.refresh(user)
        except IntegrityError as err:
            await session.rollback()
            text_err = f'Пользователь с электронным адресом "{data.email}" уже существует!'
            logger.error(f'{text_err} {err}')

    return user


async def get_user_id_by_email(email: str) -> uuid.UUID | None:
    """Crud для получения id юзера по email"""

    async with get_db().session_factory() as session:
        result = await session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if user:
            return user.id

        text_warn = f'Пользователь с электронным адресом "{email}" не найден!'
        logger.warning(text_warn)


async def get_user_by_email(email: str) -> User | None:
    """Crud для получения юзера по email"""

    async with get_db().session_factory() as session:
        result = await session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if user:
            return user

        text_warn = f'Пользователь с электронным адресом "{email}" не найден!'
        logger.warning(text_warn)
