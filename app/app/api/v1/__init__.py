"""API v1 router"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, analysis, user

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(analysis.router)
api_router.include_router(user.router)
