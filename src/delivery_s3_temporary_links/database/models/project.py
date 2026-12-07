from sqlalchemy import Boolean, String, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
import uuid
from typing import TYPE_CHECKING


from delivery_s3_temporary_links.database.models.base import Base
from delivery_s3_temporary_links.database.models.mixins import TimestampMixin, IDMixin
if TYPE_CHECKING:
    from delivery_s3_temporary_links.database.models.users import User
    from delivery_s3_temporary_links.database.models.buckets import FileProjects


class Project(IDMixin, TimestampMixin, Base):
    """Модель проекта"""

    __tablename__ = 'project'

    def __str__(self) -> str:
        return self.name

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    user_projects: Mapped[list['UserProject']] = relationship(
        'UserProject',
        back_populates='project',
        lazy='selectin'
    )

    files_projects: Mapped[list['FileProjects']] = relationship(
        'FileProjects',
        back_populates='project',
        lazy='selectin'
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )


class UserProject(IDMixin, TimestampMixin, Base):
    """Модель связь пользователя и проекта"""

    __tablename__ = 'user_project'

    def __str__(self) -> str:
        return f'{self.user_id} -> {self.project_id}'

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey('user.id'),
        nullable=False
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey('project.id'),
        nullable=False
    )

    user: Mapped['User'] = relationship(
        'User',
        back_populates='user_projects',
        lazy='selectin'
    )

    project: Mapped['Project'] = relationship(
        'Project',
        back_populates='user_projects',
        lazy='selectin'
    )

    __table_args__ = (
        UniqueConstraint(
            'user_id',
            'project_id',
            name='uq_user_project',
        ),
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )
