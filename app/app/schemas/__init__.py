"""Pydantic schemas for request/response validation"""
from pydantic import BaseModel, EmailStr, constr
from typing import List
from datetime import datetime


# ---- AUTH SCHEMAS ----

class TokenRequest(BaseModel):
    """Login token request schema"""
    username: str
    password: str


class UserCreate(BaseModel):
    """User creation schema"""
    fullname: constr(min_length=3, max_length=100)
    username: constr(min_length=3, max_length=50)
    password: constr(min_length=8)
    email: EmailStr


class UserResponse(BaseModel):
    """User response schema"""
    id: int
    username: str
    email: str
    fullname: str
    is_active: bool
    role: str

    class Config:
        from_attributes = True


# ---- CLASSIFICATION SCHEMAS ----

class ClassificationData(BaseModel):
    """Classification probabilities and class names"""
    class_probabilities: List[float]
    class_names: List[str]


class ClassificationResponse(BaseModel):
    """Classification API response"""
    predicted_class: str
    confidence: float
    time_elapsed: int
    classificationData: ClassificationData


# ---- HISTORY SCHEMAS ----

class HistoricalRecord(BaseModel):
    """Historical analysis record"""
    id: int
    user_id: int
    date: datetime
    image_name: str
    predicted_class: str
    confidence: float
    time_elapsed: int

    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    """User analysis history response"""
    history: List[HistoricalRecord]
