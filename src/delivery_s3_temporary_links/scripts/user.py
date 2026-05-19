from typer import Option, Typer
from asyncio import run
from pydantic import SecretStr

from delivery_s3_temporary_links.schemas.user import User as UserSchima
from delivery_s3_temporary_links.utils.hash import hash_password
from delivery_s3_temporary_links.database.cruds.user import new_user


app_command = Typer()


@app_command.command()
def create_admin(username: str = Option(...), passwd: str = Option(...), email: str = Option(...)) -> None:
    """Команда создания админа"""

    user = UserSchima(
        username=username,
        email=email,
        passwd_hash=SecretStr(hash_password(passwd)),
        is_active=True,
        is_admin=True
    )

    run(new_user(data=user))


@app_command.command()
def create_user(username: str = Option(...), passwd: str = Option(...), email: str = Option(...)) -> None:
    """Команда создания обычного пользователя"""

    user = UserSchima(
        username=username,
        email=email,
        passwd_hash=SecretStr(hash_password(passwd)),
        is_active=True,
        is_admin=False
    )

    run(new_user(data=user))
