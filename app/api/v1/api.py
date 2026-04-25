from fastapi import APIRouter
from app.api.v1.endpoints import auth, match, ws_match

api_router = APIRouter()

# Auth routes
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])

# Match routes
api_router.include_router(match.router, prefix="/match", tags=["Match"])

# WebSocket route (NEW)
api_router.include_router(ws_match.router, tags=["WebSocket"])

@api_router.get("/")
def root():
    return {"message": "API running 🚀"}