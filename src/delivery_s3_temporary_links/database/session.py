from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine, AsyncEngine

from delivery_s3_temporary_links.core.settings import settings


class SessionDB:
    """Управляет асинхронным подключением к базе данных."""

    def __init__(self) -> None:
        self._engine = create_async_engine(url=settings.db_settings.url_db, echo=settings.db_settings.echo_db)  # type: ignore[attr-defined]

        # фабрика для асинхронной сессии
        self._session_factory = async_sessionmaker(
            bind=self._engine,
            expire_on_commit=False,
            autocommit=False
        )

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        """Получает фабрику сессий"""

        return self._session_factory

    @property
    def async_engine(self) -> AsyncEngine:
        """Получает асинхронный движок"""

        return self._engine


@lru_cache(maxsize=1)
def get_db() -> SessionDB:
    """Получает объект SessionDB с кэшированием"""

    return SessionDB()
