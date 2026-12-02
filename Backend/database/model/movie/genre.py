from sqlalchemy import Column, Integer, Text
from ...connect.connect import Base

class GenreModel(Base):
    __tablename__ = "genre"
    __table_args__ = {"schema": "moviecheckdatabase"}

    id = Column(Integer, primary_key=True, index=True)
    name  = Column(Text, nullable=False)