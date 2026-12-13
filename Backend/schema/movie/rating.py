from pydantic import BaseModel, ConfigDict
from typing import List


# tworzenie oceny
class RatingCreateDetailsSchema(BaseModel):
    id_movie: int
    rate: int

# wynik oceny
class RatingResponseDetailsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_movie: int
    rate: int

# wszystkie oceny
class RatingAllResponseDetailsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rates: List[RatingResponseDetailsSchema] = []
