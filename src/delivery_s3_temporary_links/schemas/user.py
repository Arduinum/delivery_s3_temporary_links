from pydantic import BaseModel, SecretStr


class User(BaseModel):
    """Модель схемы для user"""

    username: str
    passwd_hash: SecretStr
    email: str
    is_active: bool
    is_admin: bool
