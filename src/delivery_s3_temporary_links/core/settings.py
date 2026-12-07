from pydantic import Field, HttpUrl, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)
from sqlalchemy.engine import URL

from delivery_s3_temporary_links.core.paths import get_file_path
from delivery_s3_temporary_links.schemas.lifecycle import BucketLifecycle


class ModelConfig(BaseSettings):
    """Модель конфигурации"""

    model_config = SettingsConfigDict(
        env_file=get_file_path(file_name='.env'),
        env_file_encoding='utf-8',
        extra='ignore'
    )


class SettingsS3(ModelConfig):
    """Настройки для s3"""

    s3_endpoint: HttpUrl
    access_key: SecretStr
    secret_key: SecretStr
    expires_in: int
    max_file_size_mb: int
    black_list_category_content: list[str]

    @property
    def max_file_size_bytes(self) -> int:
        """Получает максимальный размер файла в байтах"""

        return self.max_file_size_mb * 1024 * 1024


class SettingsApp(ModelConfig):
    """Настройки для App"""

    ip_app: str
    port_app: int
    interface: str
    workers: int
    secret: SecretStr
    allowed_hosts: str

    @property
    def ip(self) -> str:
        """Получает ip адрес"""

        return str(self.ip_app)

    @property
    def get_domains(self) -> list[str]:
        """Получает список разрешённых доменов"""

        return self.allowed_hosts.split(', ')


class SettingsRedis(ModelConfig):
    """Настройки Redis"""

    ip_redis: str
    port_redis: int
    decode_responses: bool
    prefix: str
    redis_user: str
    redis_passwd: SecretStr
    token_ttl_seconds: int

    @property
    def url_redis(self) -> str:
        """Получает url redis"""

        return f'redis://{self.redis_user}:{self.redis_passwd.get_secret_value()}@{str(self.ip_redis)}:{self.port_redis}'


class SettingsDb(ModelConfig):
    """Класс для данных бд"""

    type_and_driver_db: str
    name_db: str
    user_db: str
    password_db: SecretStr
    host_db: str
    port_db: int
    echo_db: bool

    @property
    def url_db(self) -> str:
        """Получает url db"""

        return URL.create(
            drivername=self.type_and_driver_db,
            username=self.user_db,
            password=self.password_db.get_secret_value(),
            host=self.host_db,
            port=self.port_db,
            database=self.name_db,
        ).render_as_string(hide_password=False)


class ModelLifecycleConfig(BaseSettings):
    """Модель конфигурации жизненного цикла."""

    model_config = SettingsConfigDict(
        yaml_file=get_file_path(file_name='lifecycle_conf.yml'),
        yaml_file_encoding='utf-8',
        extra='ignore',
    )

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (
            YamlConfigSettingsSource(settings_cls),
        )


class LifecycleConfig(ModelLifecycleConfig):
    """Класс для данных жизненного цикла файлов"""

    buckets: list[BucketLifecycle]


class Settings(ModelConfig):
    """Класс для данных конфига"""

    settings_s3: SettingsS3 = Field(default_factory=SettingsS3)
    settings_app: SettingsApp = Field(default_factory=SettingsApp)
    settings_redis: SettingsRedis = Field(default_factory=SettingsRedis)
    db_settings: SettingsDb = Field(default_factory=SettingsDb)


settings = Settings()
lifecycle_config = LifecycleConfig()
