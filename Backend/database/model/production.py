from sqlalchemy import Column, Integer, Text
from ..connect.connect import Base

class ProductionModel(Base):
    __tablename__ = "production"
    __table_args__ = {"schema": "moviecheckdatabase"}

    id = Column(Integer, primary_key=True, index=True)
    name  = Column(Text, nullable=False)
    logo_path = Column(Text, nullable=True)