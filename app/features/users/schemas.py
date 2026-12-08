from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr


class SchemaBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserResponse(SchemaBase):
    username: str
    email: str
    created_at: datetime


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(SchemaBase):
    access_token: str
    token_type: str


class TempUserGet(BaseModel):
    token: str


class AdminSetRole(BaseModel):
    user_id: int
    role: Literal["user", "admin", "order_manager", "product_manager"]


class SetRoleResponse(SchemaBase):
    user_id: int
    username: str
    email: str
    role: str