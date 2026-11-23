from sqlalchemy import Column, Integer, Text, ForeignKey
from ..connect.connect import Base

from database.model.movie import MovieModel
from database.model.person import PersonModel

class CastModel(Base):
    __tablename__ = "cast"
    __table_args__ = {"schema": "moviecheckdatabase"}

    id = Column(Integer, primary_key=True)
    id_person = Column(Integer, ForeignKey("moviecheckdatabase.person.id", ondelete="CASCADE"), primary_key=True)
    id_movie = Column(Integer, ForeignKey("moviecheckdatabase.movie.id", ondelete="CASCADE"), primary_key=True)
    job = Column(Text, nullable=True)
    name = Column(Text, nullable=False)
    character = Column(Text, nullable=True)
    department = Column(Text, nullable=True)
    credit_order = Column(Integer, nullable=True)