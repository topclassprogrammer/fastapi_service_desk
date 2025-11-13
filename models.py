import asyncio
from datetime import datetime
import uuid
from typing import List

from sqlalchemy import Integer, String, UUID, func, DateTime, ForeignKey, Boolean, Table, Column, UniqueConstraint, \
    CheckConstraint
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from const import POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, StatusChoices
from data_types import ModelName

DSN = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
engine = create_async_engine(DSN)
Session = async_sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase, AsyncAttrs):
    pass


class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(64), nullable=False)
    tokens: Mapped['Token'] = relationship("Token", back_populates="user", lazy="joined", cascade="delete")
    tickets: Mapped['Ticket'] = relationship("Ticket", back_populates="user", lazy="joined", cascade="delete")

    @property
    def dict(self):
        return {
            "id": self.id,
            "username": self.username
        }


class Token(Base):
    __tablename__ = 'tokens'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    token: Mapped[uuid.UUID] = mapped_column(UUID, server_default=func.gen_random_uuid(), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id), nullable=False)
    user: Mapped[User] = relationship(User, back_populates="tokens")

    @property
    def dict(self):
        return {
            "id": self.id,
            "token": str(self.token),
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat()
        }


class Ticket(Base):
    __tablename__ = 'tickets'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    topic: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[StatusChoices] = mapped_column(String, nullable=False)
    user_id: Mapped[User] = mapped_column(ForeignKey(User.id), nullable=False)
    user: Mapped[User] = relationship(User, back_populates="tickets")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    @property
    def dict(self):
        return {
            "id": self.id,
            "topic": self.topic,
            "description": self.description,
            "status": self.status,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat()
        }

async def init_orm():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


async def main():
    await init_orm()


ORM_OBJECT = User | Ticket | Token
ORM_CLS = type[User] | type[Ticket] | type[Token]


if __name__ == '__main__':
    asyncio.run(main())


