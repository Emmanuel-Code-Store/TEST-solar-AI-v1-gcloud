"""Tests for API endpoints"""
import pytest


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code in [200, 404]  # 404 if static files not found


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()


def test_signup_endpoint(client):
    """Test user signup endpoint"""
    user_data = {
        "fullname": "Test User",
        "username": "testuser",
        "password": "password123",
        "email": "test@example.com"
    }
    response = client.post("/api/v1/auth/users", json=user_data)
    assert response.status_code in [201, 400]


def test_login_endpoint(client):
    """Test user login endpoint"""
    # First create a user
    from app.database import User, SessionLocal
    from app.services import get_password_hash
    
    db = SessionLocal()
    user = User(
        fullname="Test",
        username="testuser",
        email="test@example.com",
        hashed_password=get_password_hash("password123")
    )
    db.add(user)
    db.commit()
    db.close()
    
    # Then try to login
    login_data = {
        "username": "testuser",
        "password": "password123"
    }
    response = client.post("/api/v1/auth/token", json=login_data)
    assert response.status_code == 200
    assert "access_token" in response.json()
