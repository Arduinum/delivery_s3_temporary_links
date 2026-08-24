from pydantic import BaseModel


class LifecycleFilter(BaseModel):
    prefix: str


class LifecycleExpiration(BaseModel):
    days: int


class LifecycleRule(BaseModel):
    id: str
    status: str
    filter: LifecycleFilter
    expiration: LifecycleExpiration


class BucketLifecycle(BaseModel):
    """Модель для жизненного цикла файлов в бакете"""

    name: str
    rules: list[LifecycleRule]
