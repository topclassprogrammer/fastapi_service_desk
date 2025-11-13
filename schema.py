from pydantic import BaseModel, field_validator

from utils import hash_password


class UserResponse(BaseModel):
    id: int
    username: str


class UserRequest(BaseModel):
    username: str
    password: str

    @field_validator('password')
    @classmethod
    def validate_password(cls, value):
        min_length = 8
        if len(value) < min_length:
            raise ValueError(f'Password must be at least {min_length} characters')
        value = hash_password(value)
        return value


class TicketRequest(BaseModel):
    topic: str
    description: str
    status: str


class TicketResponse(BaseModel):
    topic: str
    description: str
    status: str
    user_id: int
    created_at: str
