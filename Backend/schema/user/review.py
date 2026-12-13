from pydantic import BaseModel, ConfigDict
from typing import List
from datetime import date


# tworzenie recenzji
class ReviewCreateDetailsSchema(BaseModel):
    id_movie: int
    text_review: str


# Aktualizacja recenzji
class ReviewEditDetailsSchema(BaseModel):
    text_review: str


# wynik recenzji
class ReviewResponseDetailsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_movie: int
    text_review: str
    created_date: date


# wszystkie recenzje
class ReviewAllResponseDetailsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    reviews: List[ReviewResponseDetailsSchema] = []