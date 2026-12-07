from enum import StrEnum


class AccessType(StrEnum):
    """Типы доступов"""

    PUBLIC = 'public'
    PRIVATE = 'private'


class StatusFile(StrEnum):
    """Статусы файла"""

    PENDING = 'pending'
    ACTIVE = 'active'
    FAILED = 'failed'
    DELETED = 'deleted'
