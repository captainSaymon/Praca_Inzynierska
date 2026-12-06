from pydantic import BaseModel
from typing import Optional, List
from datetime import date


class MovieShortSearchSchema(BaseModel):
    id: int
    title: str
    release_date: date

    class Config:
        from_attributes = True

class PersonShortSearchSchema(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

class UserShortSearchSchema(BaseModel):
    id: int
    nickname: str

    class Config:
        from_attributes = True

class SearchSchema(BaseModel):
    movie: List[MovieShortSearchSchema] = []
    person: List[PersonShortSearchSchema] = []
    user: List[UserShortSearchSchema] = []