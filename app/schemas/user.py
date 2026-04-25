from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    weight: int
    experience: str
    latitude: float
    longitude: float

class UserLogin(BaseModel):
    email: EmailStr
    password: str