import uuid

from pydantic import BaseModel

from delivery_s3_temporary_links.enum.files import AccessType


class Bucket(BaseModel):
    """Модель схемы для бакет"""

    name: str
    is_active: bool


class ObjectKey(BaseModel):
    """Модель схемы для кдюча объекта"""

    name: str
    bucket_id: int
    is_active: bool
    access_type: AccessType


class FilesS3(BaseModel):
    """Модель схемы для файла в s3"""

    owner_id: uuid.UUID
    object_key_id: int
    file_hash: str
    name: str
    status_file: str
