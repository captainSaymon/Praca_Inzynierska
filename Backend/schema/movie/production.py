from pydantic import BaseModel

    
# Dane o Produkcji
class ProductionSchema(BaseModel):
    id: int
    name: str

# Dane o produkcjach filmow
class MovieProductionsSchema(BaseModel):
    id_production: int
    id_movie: int