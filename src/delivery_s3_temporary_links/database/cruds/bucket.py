from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from delivery_s3_temporary_links.core.logger import logger
from delivery_s3_temporary_links.database.models.buckets import Bucket, ObjectKey
from delivery_s3_temporary_links.database.session import get_db
from delivery_s3_temporary_links.schemas.bucket import Bucket as BucketSchima
from delivery_s3_temporary_links.schemas.bucket import ObjectKey as ObjectKeySchima

logger.name = __name__


async def new_bucket(data: BucketSchima) -> Bucket:
    """Crud для создания нового бакета"""

    bucket = Bucket(**data.model_dump())

    async with get_db().session_factory() as session:
        session.add(bucket)
        try:
            await session.commit()
            await session.refresh(bucket)
        except IntegrityError:
            await session.rollback()
            text_err = f'Bucket с именем "{data.name}" уже существует!'
            logger.error(text_err)

    return bucket


async def get_bucket_by_name(name: str) -> Bucket | None:
    """Crud для получения бакета по его имени"""

    async with get_db().session_factory() as session:
        result = await session.execute(select(Bucket).where(Bucket.name == name))
        bucket = result.scalar_one_or_none()

        if bucket:
            return bucket

        text_warn = f'Бакет с названием "{name}" не найден!'
        logger.warning(text_warn)


async def new_objectkey(data: ObjectKeySchima) -> ObjectKey | None:
    """Crud для создания нового ключа объекта"""

    objectkey = ObjectKey(**data.model_dump())

    async with get_db().session_factory() as session:
        session.add(objectkey)
        try:
            await session.commit()
            await session.refresh(objectkey)
        except IntegrityError:
            await session.rollback()
            text_err = f'ObjectKey с именем "{data.name}" уже существует!'
            logger.error(text_err)

    return objectkey


async def get_objectkey_id_by_names(bucket_name: str, object_name: str) -> int | None:
    """Crud для получения id ключа объекта по его названию"""

    async with get_db().session_factory() as session:
        result = await session.execute(
            select(ObjectKey)
            .join(ObjectKey.bucket)
            .where(
                Bucket.name == bucket_name,
                ObjectKey.name == object_name
            )
        )
        objectkey = result.scalar_one_or_none()

        if objectkey:
            return objectkey.id

        text_warn = f'Объект с названием "{object_name}" из бакета {bucket_name} не найден!'
        logger.warning(text_warn)
