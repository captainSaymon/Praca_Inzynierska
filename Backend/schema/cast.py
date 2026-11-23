from pydantic import BaseModel, Field, ConfigDict
from typing import Optional



class CastSchema(BaseModel):
    id_person: int
    id_movie: int
    name: str
    character: Optional[str] = None
    known_for_department: Optional[str] = None
    job: Optional[str] = None
    credit_order: Optional[int] = Field(default=None, alias="order")

    model_config = ConfigDict(populate_by_name=True)