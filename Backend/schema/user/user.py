from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date

    
# Dane o Użytkowniku
class UsersResponseDetailsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    nickname: str
    birthday: date
    gender: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None


class UserRegisterDetailsSchema(BaseModel):
    email: str
    nickname: str
    password: str
    birthday: date


class UserLoginDetailsSchema(BaseModel):
    nickname: str
    password: str


class UserDeleteDetailsSchema(BaseModel):
    password: str


class UsersUpdateDetailsSchema(BaseModel):
    email: Optional[str] = None
    nickname: Optional[str] = None
    password: Optional[str] = None
    birthday: Optional[date] = None
    gender: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None


class CodeSchema(BaseModel):
    id: str
    code: str


class RegenerateCodeSchema(BaseModel):
    id: str