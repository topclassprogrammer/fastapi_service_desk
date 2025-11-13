import uuid

from models import Session, Token
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Annotated
from fastapi import Depends, Header, HTTPException


async def get_session() -> AsyncSession:
    async with Session() as session:
        return session

SessionDependency = Annotated[AsyncSession, Depends(get_session, use_cache=True)]


async def get_token(x_token: Annotated[uuid.UUID, Header()],
                    session: SessionDependency):
    token_query = select(Token).where(Token.token == x_token)
    token = await session.scalar(token_query)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid token")
    return token


TokenDependency = Annotated[Token, Depends(get_token)]
