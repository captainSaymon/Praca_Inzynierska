from sqlalchemy import Column, Integer, ForeignKey
from ...connect.connect import Base

from database.model.movie.movie import MovieModel
from database.model.movie.production import ProductionModel

class MovieProductionModel(Base):
    __tablename__ = "movieproduction"
    __table_args__ = {"schema": "moviecheckdatabase"}

    id_production = Column(Integer, ForeignKey("moviecheckdatabase.production.id", ondelete="CASCADE"), primary_key=True)
    id_movie = Column(Integer, ForeignKey("moviecheckdatabase.movie.id", ondelete="CASCADE"), primary_key=True)