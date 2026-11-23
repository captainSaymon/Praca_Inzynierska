from pydantic import BaseModel
from typing import Optional


    
# Dane o Produkcji
class ProductionSchema(BaseModel):
    id: int
    name: str
    logo_path: Optional[str] = None


# Dane o produkcjach filmow
class MovieProductions(BaseModel):
    id_production: int
    id_movie: int