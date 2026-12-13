from pydantic import BaseModel, ConfigDict
from typing import List
from datetime import date


class MovieShortSearchSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    release_date: date


class PersonShortSearchSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserShortSearchSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nickname: str


class SearchSchema(BaseModel):
    movie: List[MovieShortSearchSchema] = []
    person: List[PersonShortSearchSchema] = []
    user: List[UserShortSearchSchema] = []