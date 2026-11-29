from sqlalchemy import Column, Integer, LargeBinary, String, quoted_name
from ...connect.connect import Base


class ImageModel(Base):
    __tablename__ = quoted_name("images", True)
    __table_args__ = {"schema": "moviecheckdatabase"}

    id = Column(Integer, primary_key=True, nullable=False)
    type_data = Column(String(16), primary_key=True, nullable=False)
    image_data = Column(LargeBinary, nullable=True)