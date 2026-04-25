from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.services.matching import find_nearby_users

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/nearby/{user_id}")
def get_nearby_users(user_id: int, db: Session = Depends(get_db)):
    current_user = db.query(User).filter(User.id == user_id).first()

    if not current_user:
        return {"error": "User not found"}

    all_users = db.query(User).all()

    nearby_users = find_nearby_users(current_user, all_users)

    return {"nearby_users": nearby_users}