from delivery_s3_temporary_links.enum.files import StatusFile
from sqlalchemy import select, exists
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from delivery_s3_temporary_links.database.session import get_db
from delivery_s3_temporary_links.database.models.users import User
from delivery_s3_temporary_links.database.models.buckets import FileGroups, FileProjects, FileS3, ObjectKey
from delivery_s3_temporary_links.database.models.project import UserProject
from delivery_s3_temporary_links.schemas.bucket import FilesS3 as FileS3Schima
from delivery_s3_temporary_links.core.logger import logger


logger.name = __name__


async def new_file(data: FileS3Schima) -> FileS3 | None:
    """Crud для создания нового файла"""

    file_s3 = FileS3(**data.model_dump())

    async with get_db().session_factory() as session:
        session.add(file_s3)
        try:
            await session.commit()
            await session.refresh(file_s3)
        except IntegrityError:
            await session.rollback()
            text_err = f'Файл "{data.name}" c хешем {data.file_hash} уже существует!'
            logger.error(text_err)

    return file_s3


async def get_file(folder: str, name: str, file_hash: str | None) -> FileS3 | None:
    """Crud для получения файла"""

    async with get_db().session_factory() as session:
        conditions = [
            FileS3.name == name,
            ObjectKey.name == folder,
        ]

        if file_hash is not None:
            conditions.append(FileS3.file_hash == file_hash)

        result = await session.execute(
            select(FileS3)
            .join(ObjectKey)
            .options(selectinload(FileS3.object_key))
            .where(*conditions)
        )
        return result.scalar_one_or_none()


async def is_file_group_exist(user: User, file_id: int) -> bool:
    """Проверяет есть ли группа файла у юзера"""

    async with get_db().session_factory() as session:
        result = await session.execute(
            select(
                exists().select_from(FileGroups).where(
                    FileGroups.group_id == user.group_id,
                    FileGroups.file_id == file_id
                )
            )
        )
        return result.scalar_one()


async def is_user_project_file_exist(user: User, file_id: int) -> bool:
    """Проверяет есть ли проект у юзера + файл в проекте"""

    async with get_db().session_factory() as session:
        result = await session.execute(
            select(
                exists().select_from(FileProjects).join(
                    UserProject,
                    UserProject.project_id == FileProjects.project_id
                ).where(
                    FileProjects.file_id == file_id,
                    UserProject.user_id == user.id,
                    UserProject.is_active.is_(True)
                )
            )
        )

        return result.scalar_one()


async def is_user_project_exist(user: User, project_id: int) -> bool:
    """Проверяет есть ли проект у юзера"""

    async with get_db().session_factory() as session:
        result = await session.execute(
            select(
                exists().select_from(UserProject).where(
                    UserProject.project_id == project_id,
                    UserProject.user_id == user.id,
                    UserProject.is_active.is_(True)
                )
            )
        )

        return result.scalar_one()


async def update_file_status(status_file: str, file_id: int) -> FileS3 | None:
    """Обновляет статус файла"""

    async with get_db().session_factory() as session:
        file = await session.get(FileS3, file_id)

        if file:
            file.status_file = StatusFile(status_file)
            await session.commit()

        return file
