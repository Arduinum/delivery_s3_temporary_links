import uuid
from datetime import datetime

from sqlalchemy import UUID, DateTime, Integer, func
from sqlalchemy.orm import Mapped, mapped_column


class IDMixin:
    """Миксин для id"""

    id: Mapped[int] = mapped_column(
        Integer,
        name='id',
        primary_key=True,
        autoincrement=True
    )


class UUIDMixin:
    """Миксин для uuid"""

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),  # гарантирует уникальность
        primary_key=True,
        default=uuid.uuid4,
        name='id'
    )


class TimestampMixin:
    """Миксин для дат создания и обновления"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=datetime.now
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )
