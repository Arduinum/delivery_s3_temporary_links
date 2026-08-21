from sqlalchemy import Boolean, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from delivery_s3_temporary_links.database.models.base import Base
from delivery_s3_temporary_links.database.models.mixins import TimestampMixin, UUIDMixin, IDMixin
from delivery_s3_temporary_links.database.models.project import UserProject
if TYPE_CHECKING:
    from delivery_s3_temporary_links.database.models.buckets import FileGroups


class User(UUIDMixin, TimestampMixin, Base):
    """Модель пользователя"""

    __tablename__ = 'user'

    def __str__(self) -> str:
        return f'{self.username} {self.email}'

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

    group_id: Mapped[int] = mapped_column(
        ForeignKey('group.id'),
        nullable=True
    )

    user_projects: Mapped[list['UserProject']] = relationship(
        'UserProject',
        back_populates='user'
    )

    group: Mapped['Group'] = relationship(
        back_populates='users'
    )


class Group(IDMixin, TimestampMixin, Base):
    """Модель группы"""

    __tablename__ = 'group'

    def __str__(self) -> str:
        return self.name

    name: Mapped[str] = mapped_column(
        String(length=255),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    file_groups: Mapped[list['FileGroups']] = relationship(
        'FileGroups',
        back_populates='group',
    )

    users: Mapped[list['User']] = relationship(
        back_populates='group'
    )
