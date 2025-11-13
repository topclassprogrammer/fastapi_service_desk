import json

import fastapi
from dotenv import load_dotenv
from fastapi import HTTPException
from kafka import KafkaProducer

from const import TICKETS_TOPIC, BOOTSTRAP_SERVERS
from lifespan import lifespan
from dependencies import TokenDependency, SessionDependency
from models import User, Token, Ticket
from schema import UserResponse, UserRequest, TicketResponse, TicketRequest
from utils import add_item, get_item, delete_item, ProducerSuccessHandler, ProducerErrorHandler


load_dotenv()

app = fastapi.FastAPI(
    title="Kafka Application",
    version="0.0.1",
    description="...",
    lifespan=lifespan
)


async def check_ownership(orm_cls, user_id, session, token):
    user = await get_item(session, orm_cls, user_id)
    if user.tokens.token != token.token:
        raise HTTPException(status_code=403, detail="You cannot modify this item as it does not belong to you")
    return user


@app.get("/user/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, session: SessionDependency, token: TokenDependency):
    user = await get_item(session, User, user_id)
    return user.dict


@app.post("/user", response_model=UserResponse)
async def create_user(json_data: UserRequest, session: SessionDependency):
    user = User(**json_data.dict())
    await add_item(session, user)
    token = Token(user_id=user.id)
    await add_item(session, token)
    return user.dict


@app.patch("/user/{user_id}", response_model=UserResponse)
async def update_user(json_data: UserRequest, user_id: int, session: SessionDependency, token: TokenDependency):
    await check_ownership(User, user_id, session, token)
    user = await get_item(session, User, user_id)
    for key, value in json_data.dict(exclude_unset=True).items():
        setattr(user, key, value)
    await add_item(session, user)
    return user.dict


@app.delete("/user/{user_id}", response_model=UserResponse)
async def delete_user(user_id: int, session: SessionDependency, token: TokenDependency):
    user = await check_ownership(User, user_id, session, token)
    await delete_item(session, User, user.id)
    return user.dict


@app.get("/ticket/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int, session: SessionDependency, token: TokenDependency):
    ticket = await get_item(session, Ticket, ticket_id)
    return ticket.dict


@app.post("/ticket", response_model=TicketResponse)
async def create_ticket(json_data: TicketRequest, session: SessionDependency, token: TokenDependency):
    json_data = json_data.dict()
    json_data['user_id'] = token.user_id
    ticket = Ticket(**json_data)
    await add_item(session, ticket)

    producer = KafkaProducer(bootstrap_servers=BOOTSTRAP_SERVERS)
    key = str(ticket.user_id)
    value = json.dumps(ticket.dict)
    producer.send(topic=TICKETS_TOPIC,
                  key=key.encode(),
                  value=value.encode()). \
        add_callback(ProducerSuccessHandler(value)). \
        add_errback(ProducerErrorHandler(value))
    producer.flush()
    return ticket.dict
