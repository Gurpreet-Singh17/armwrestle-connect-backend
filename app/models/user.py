from sqlalchemy import Column, Integer, String, Float
from app.db.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)

    name = Column(String)
    weight = Column(Integer)
    experience = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)