from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate, UserLogin
from app.models.user import User, Base
from app.db.session import SessionLocal, engine
from app.services.auth import hash_password, verify_password, create_access_token

router = APIRouter()

# Base.metadata.create_all(bind=engine) thhis line removed

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    db_user = User(
        email=user.email,
        hashed_password=hash_password(user.password),
        name=user.name,
        weight=user.weight,
        experience=user.experience,
        latitude=user.latitude,
        longitude=user.longitude
    )
    db.add(db_user)
    db.commit()
    return {"message": "User created"}

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user or not verify_password(user.password, db_user.hashed_password):
        return {"error": "Invalid credentials"}

    token = create_access_token({"sub": db_user.email})
    return {"access_token": token}