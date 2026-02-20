#!/usr/bin/env python
"""
Setup script to create test users and verify database connection
"""
import sys
import os
from app.database import SessionLocal, init_db, User
from app.services import get_password_hash

def create_test_user(username: str, password: str, email: str, fullname: str = None):
    """Create a test user in the database"""
    if fullname is None:
        fullname = username.replace("-", " ").title()
    
    db = SessionLocal()
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.username == username).first()
        if existing_user:
            print(f"✓ User '{username}' already exists (ID: {existing_user.id})")
            return existing_user
        
        # Create new user
        hashed_password = get_password_hash(password)
        new_user = User(
            username=username,
            email=email,
            fullname=fullname,
            hashed_password=hashed_password,
            is_active=True,
            role="user"
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        print(f"✓ Created user '{username}' (ID: {new_user.id})")
        return new_user
    except Exception as e:
        print(f"✗ Error creating user: {e}")
        db.rollback()
        return None
    finally:
        db.close()

def main():
    print("\n╔═══════════════════════════════════════════════════════════════╗")
    print("║           Database Setup & Test User Creation                ║")
    print("╚═══════════════════════════════════════════════════════════════╝\n")
    
    # Initialize database
    print("📊 Initializing database tables...")
    try:
        init_db()
        print("✓ Database tables initialized\n")
    except Exception as e:
        print(f"✗ Database initialization failed: {e}\n")
        return 1
    
    # Create test users
    print("👤 Creating test users...\n")
    users = [
        {
            "username": "solar-ai",
            "password": "SuperSecurePass123!",
            "email": "solar-ai@example.com",
            "fullname": "Solar AI"
        },
        {
            "username": "admin",
            "password": "Admin@123456",
            "email": "admin@example.com",
            "fullname": "Administrator"
        },
        {
            "username": "test-user",
            "password": "TestUser@123",
            "email": "test@example.com",
            "fullname": "Test User"
        }
    ]
    
    created_users = []
    for user_data in users:
        user = create_test_user(**user_data)
        if user:
            created_users.append(user_data)
    
    print("\n╔═══════════════════════════════════════════════════════════════╗")
    print("║                    LOGIN CREDENTIALS                         ║")
    print("╚═══════════════════════════════════════════════════════════════╝\n")
    
    for user_data in created_users:
        print(f"Username: {user_data['username']}")
        print(f"Password: {user_data['password']}")
        print(f"Email:    {user_data['email']}\n")
    
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║                  HOW TO LOGIN                                ║")
    print("╚═══════════════════════════════════════════════════════════════╝\n")
    
    print("1️⃣  Make sure the app is running:")
    print("   python main.py\n")
    
    print("2️⃣  Use the CORRECT endpoint with /api/v1/ prefix:")
    print("   POST http://localhost:8080/api/v1/auth/token\n")
    
    print("3️⃣  Send JSON payload:")
    print('   {"username": "solar-ai", "password": "SuperSecurePass123!"}\n')
    
    print("4️⃣  Expected response:")
    print('   {"access_token": "eyJ...", "token_type": "bearer"}\n')
    
    print("5️⃣  Use the token in Authorization header for protected routes:")
    print('   Authorization: Bearer <your_access_token>\n')
    
    print("📝 API Documentation:")
    print("   http://localhost:8080/docs\n")
    
    print("✓ Setup complete!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
