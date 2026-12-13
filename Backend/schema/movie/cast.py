from pydantic import BaseModel, Field
from typing import Optional



class CastSchema(BaseModel):
    id_person: int
    id_movie: int
    character: Optional[str] = None
    department: Optional[str] = None
    credit_order: Optional[int] = Field(default=None, alias="order")