from sqlalchemy import Column, Integer, ForeignKey
from ...connect.connect import Base

from database.model.movie.movie import MovieModel
from database.model.movie.genre import GenreModel

class MovieGenresModel(Base):
    __tablename__ = "moviegenres"
    __table_args__ = {"schema": "moviecheckdatabase"}

    id_genre = Column(Integer, ForeignKey("moviecheckdatabase.genre.id", ondelete="CASCADE"), primary_key=True)
    id_movie = Column(Integer, ForeignKey("moviecheckdatabase.movie.id", ondelete="CASCADE"), primary_key=True)