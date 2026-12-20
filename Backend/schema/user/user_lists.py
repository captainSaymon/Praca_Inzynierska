from pydantic import BaseModel, ConfigDict
from datetime import date


# Element listy
class ListElementSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_movie: int
    added_date: date