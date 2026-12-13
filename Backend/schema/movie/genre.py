from pydantic import BaseModel


    
# Dane o Gatunkach
class GenreSchema(BaseModel):
    id: int
    name: str


# Dane o gatunkach filmu
class MovieGenresSchema(BaseModel):
    id_genre: int
    id_movie: int