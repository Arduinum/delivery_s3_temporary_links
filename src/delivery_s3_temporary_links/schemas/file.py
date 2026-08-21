from pydantic import BaseModel


class UploadFileS3Request(BaseModel):
    """Модель схемы для запроса на загрузку файла в s3"""

    name: str
    size: int
    content_type: str
    file_hash: str


class UpdateStatusFileRequest(BaseModel):
    """Модель схемы для запроса на обновление статуса файла"""

    status_code: int
