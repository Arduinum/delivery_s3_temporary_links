import uuid

from sqlalchemy import UUID, Boolean, Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from delivery_s3_temporary_links.database.models.base import Base
from delivery_s3_temporary_links.database.models.mixins import IDMixin, TimestampMixin
from delivery_s3_temporary_links.enum.files import AccessType, StatusFile
from delivery_s3_temporary_links.database.models.users import Group
if TYPE_CHECKING:
    from delivery_s3_temporary_links.database.models.project import Project


class Bucket(IDMixin, TimestampMixin, Base):
    """Модель бакета"""

    __tablename__ = 'bucket'

    name: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    object_keys: Mapped[list['ObjectKey']] = relationship(
        back_populates='bucket',
        cascade='all, delete-orphan'
    )


class ObjectKey(IDMixin, TimestampMixin, Base):
    """Модель ключа объекта"""

    __tablename__ = 'object_key'

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    bucket_id: Mapped[int] = mapped_column(
        ForeignKey('bucket.id'),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    access_type: Mapped[AccessType] = mapped_column(
        Enum(AccessType),
        nullable=False
    )

    bucket: Mapped['Bucket'] = relationship(
        back_populates='object_keys'
    )

    files: Mapped[list['FileS3']] = relationship(
        back_populates='object_key',
        cascade='all, delete-orphan'
    )

    __table_args__ = (
        UniqueConstraint(
            'bucket_id',
            'name',
            name='uq_objectkey_bucket_name'
        ),
    )


class FileS3(IDMixin, TimestampMixin, Base):
    """Модель хранения файла в s3"""

    __tablename__ = 'file'

    def __str__(self) -> str:
        return self.name

    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID,
        ForeignKey('user.id'),
        nullable=False
    )

    object_key_id: Mapped[int] = mapped_column(
        ForeignKey('object_key.id'),
        nullable=False
    )

    object_key: Mapped['ObjectKey'] = relationship(
        back_populates='files'
    )

    name: Mapped[str] = mapped_column(
        String(length=255),
        nullable=False,
        unique=False
    )

    file_groups: Mapped[list['FileGroups']] = relationship(
        'FileGroups',
        back_populates='file'
    )

    file_projects: Mapped[list['FileProjects']] = relationship(
        'FileProjects',
        back_populates='file'
    )

    status_file: Mapped[StatusFile] = mapped_column(
        Enum(StatusFile),
        nullable=False,
        default=StatusFile.ACTIVE
    )

    file_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True
    )

    __table_args__ = (
        UniqueConstraint(
            'object_key_id',
            'name',
            name='uq_file_objectkey_name'
        ),
    )


class FileGroups(IDMixin, TimestampMixin, Base):
    """Модель связи файла и групп"""

    __tablename__ = 'file_groups'

    file_id: Mapped[int] = mapped_column(
        ForeignKey('file.id'),
        nullable=False
    )

    group_id: Mapped[int] = mapped_column(
        ForeignKey('group.id'),
        nullable=False,
    )

    file: Mapped['FileS3'] = relationship(
        'FileS3',
        back_populates='file_groups',
    )

    group: Mapped['Group'] = relationship(
        'Group',
        back_populates='file_groups',
    )


class FileProjects(IDMixin, TimestampMixin, Base):
    __tablename__ = 'file_project'

    file_id: Mapped[int] = mapped_column(
        ForeignKey('file.id'),
        primary_key=True,
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey('project.id'),
        primary_key=True,
    )

    file: Mapped['FileS3'] = relationship(
        'FileS3',
        back_populates='file_projects',
    )

    project: Mapped['Project'] = relationship(
        'Project',
        back_populates='files_projects',
    )
