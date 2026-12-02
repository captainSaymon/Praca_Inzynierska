from sqlalchemy import Boolean, Column, Float, Integer, String, Text, Date, BigInteger
from sqlalchemy.dialects.postgresql import ARRAY
from ...connect.connect import Base

class MovieModel(Base):
  __tablename__ = "movie"
  __table_args__ = {"schema": "moviecheckdatabase"}

  id = Column(Integer, primary_key=True, index=True)
  adult = Column(Boolean, nullable=False, default=False)
  budget = Column(Integer, nullable=True)
  origin_country = Column(ARRAY(Text), nullable=True)
  original_title = Column(String(255), nullable=True)
  overview = Column(Text, nullable=True)
  popularity = Column(Float, nullable=True)
  poster_path = Column(Text, nullable=True)
  release_date = Column(Date, nullable=True)
  revenue = Column(Integer, nullable=True)
  runtime = Column(Integer, nullable=True)
  status = Column(String(50), nullable=True)
  title = Column(String(255), nullable=False)
  vote_average = Column(Float, nullable=True)
  vote_count = Column(Integer, nullable=True)
  moviecheck_sum = Column(BigInteger, nullable=False, default=0, server_default="0")
  moviecheck_count = Column(Integer, nullable=False, default=0, server_default="0")