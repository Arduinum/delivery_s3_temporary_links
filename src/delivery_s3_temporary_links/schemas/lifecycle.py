from pydantic import BaseModel, Field, ConfigDict


class ConfiDictBase():
    """Базовый коласс для имён"""

    model_config = ConfigDict(populate_by_name=True)


class LifecycleFilter(BaseModel, ConfiDictBase):
    prefix: str = Field(alias='Prefix')


class LifecycleExpiration(BaseModel, ConfiDictBase):
    days: int = Field(alias='Days')


class LifecycleRule(BaseModel, ConfiDictBase):
    id: str = Field(alias='ID')
    status: str = Field(alias='Status')
    filter: LifecycleFilter = Field(alias='Filter')
    expiration: LifecycleExpiration = Field(alias='Expiration')


class BucketLifecycle(BaseModel):
    """Модель для жизненного цикла файлов в бакете"""

    name: str
    rules: list[LifecycleRule]
