from sqlalchemy import Column, Integer, Text, Date, DateTime, text
from ...connect.connect import Base


class VerificationModel(Base):
    __tablename__ = "verifiedaccount"
    __table_args__ = {"schema": "moviecheckdatabase"}

    id = Column(Integer, primary_key=True)
    email = Column(Text, unique=True, nullable=False)
    nickname = Column(Text, unique=True, nullable=False)
    password = Column(Text, nullable=False)
    birthday = Column(Date, nullable=False)
    code = Column(Text, nullable=False)
    code_expires = Column(DateTime(timezone=True), nullable=False)
    expires = Column(DateTime(timezone=True), nullable=False, server_default=text("NOW() + INTERVAL '30 minutes'"))
    attempts = Column(Integer, nullable=False, default=0)
    send_count = Column(Integer, nullable=False, default=1)