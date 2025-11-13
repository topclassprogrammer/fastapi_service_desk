import bcrypt
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from logger import Logger
from models import ORM_OBJECT, ORM_CLS


async def add_item(session: AsyncSession, item: ORM_OBJECT) -> ORM_OBJECT:
    session.add(item)
    try:
        await session.commit()
    except IntegrityError as err:
        if err.orig.pgcode == "23505":
            raise HTTPException(status_code=409, detail="Item already exists")
        raise err
    return item


async def get_item(session: AsyncSession, orm_cls: ORM_CLS, item_id) -> ORM_OBJECT:
    item = await session.get(orm_cls, item_id)
    if not item:
        raise HTTPException(status_code=409, detail="Item not found")
    return item


async def delete_item(session: AsyncSession, orm_cls: ORM_CLS, item_id) -> ORM_OBJECT:
    item = await get_item(session, orm_cls, item_id)
    await session.delete(item)
    await session.commit()


def hash_password(password):
    password = password.encode()
    password = bcrypt.hashpw(password, bcrypt.gensalt())
    password = password.decode()
    return password


class ProducerSuccessHandler:
    def __init__(self, dict_):
        self.dict_ = dict_
    def __call__(self, rec_metadata):
        Logger().logger.info(f"""
        Successfully produced {self.dict_}
        to topic {rec_metadata.topic}
        and partition {rec_metadata.partition}
        at offset {rec_metadata.offset}""")


class ProducerErrorHandler:
    def __init__(self, dict_):
        self.dict_ = dict_
    def __call__(self, ex):
        Logger().logger.info(f"Failed producing {self.dict_}", exc_info=True)


