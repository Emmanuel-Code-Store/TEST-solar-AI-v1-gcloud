"""API router initialization"""
from fastapi import APIRouter
from app.api.v1 import api_router

router = APIRouter()

__all__ = ['api_router']
