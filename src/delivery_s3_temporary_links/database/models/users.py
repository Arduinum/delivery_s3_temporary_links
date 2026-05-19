from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from delivery_s3_temporary_links.database.models.base import Base
from delivery_s3_temporary_links.database.models.mixins import TimestampMixin, UUIDMixin


class User(UUIDMixin, TimestampMixin, Base):
    """Модель пользователя"""

    __tablename__ = 'user'

    username: Mapped[str] = mapped_column(
        String(length=200),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(length=100),
        unique=True,
        nullable=False
    )

    passwd_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    is_admin: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )
