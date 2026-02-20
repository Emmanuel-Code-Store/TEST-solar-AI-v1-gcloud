# Authentication & API Login Guide

## ⚠️ The Issue You Encountered

You got a **404 Not Found** error because the endpoint URL was incorrect.

### ❌ Wrong URL (404 Error)
```
POST http://0.0.0.0:8080/auth/token
```

### ✅ Correct URL (Works!)
```
POST http://0.0.0.0:8080/api/v1/auth/token
```

**Reason**: In the new restructured project, all API endpoints are versioned and prefixed with `/api/v1/`

---

## 🔐 Step-by-Step Login Process

### Step 1: Ensure Database is Initialized
The database has been set up with test users. The following credentials are now available:

**Test User Credentials:**
```
Username: solar-ai
Password: SuperSecurePass123!
Email:    solar-ai@example.com
```

Additional test accounts:
```
Username: admin
Password: Admin@123456

Username: test-user
Password: TestUser@123
```

### Step 2: Make the Login Request

**Endpoint:**
```
POST http://localhost:8080/api/v1/auth/token
```

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "username": "solar-ai",
  "password": "SuperSecurePass123!"
}
```

### Step 3: Receive Access Token

**Successful Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Step 4: Use Token for Protected Routes

**Protected Endpoint Example:**
```
GET http://localhost:8080/api/v1/user/analyse-history
```

**Headers with Token:**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Cookie: access_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 📚 All Available Authentication Endpoints

### Public Endpoints (No Auth Required)

#### 1. **Sign Up - Create New User**
```
POST /api/v1/auth/users
Content-Type: application/json

{
  "fullname": "John Doe",
  "username": "john-doe",
  "password": "SecurePassword123!",
  "email": "john@example.com"
}
```

#### 2. **Login - Get Access Token**
```
POST /api/v1/auth/token
Content-Type: application/json

{
  "username": "solar-ai",
  "password": "SuperSecurePass123!"
}
```

#### 3. **Login with Google OAuth**
```
GET /api/v1/auth/login/google
```

#### 4. **Login with GitHub OAuth**
```
GET /api/v1/auth/login/github
```

#### 5. **Serve Login Page**
```
GET /api/v1/auth/login
```

#### 6. **Serve Signup Page**
```
GET /api/v1/auth/signup
```

#### 7. **Logout**
```
GET /api/v1/auth/logout
```

---

## 🔒 Protected Endpoints (Auth Required)

### User Routes

#### Get User Analysis History
```
GET /api/v1/user/analyse-history
Authorization: Bearer <token>
```

**Response:**
```json
{
  "history": [
    {
      "id": 1,
      "user_id": 1,
      "date": "2026-02-20T09:00:00",
      "image_name": "panel_001.jpg",
      "predicted_class": "Clean",
      "confidence": 0.95,
      "time_elapsed": 120
    }
  ]
}
```

### Analysis Routes

#### Classify Solar Panel Image
```
POST /api/v1/analysis/classify
Authorization: Bearer <token>
Content-Type: multipart/form-data

[Form data with image file]
```

**Response:**
```json
{
  "predicted_class": "Clean",
  "confidence": 0.95,
  "time_elapsed": 120,
  "classificationData": {
    "class_probabilities": [0.02, 0.95, 0.01, 0.01, 0.01, 0.0, 0.0],
    "class_names": ["Bird-drop", "Clean", "Dusty", "Electrical-Damage", "Physical-Damage", "Snow-Covered", "Dirty"]
  }
}
```

---

## 🧪 Testing with cURL

### Test Login
```bash
curl -X POST http://localhost:8080/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{
    "username": "solar-ai",
    "password": "SuperSecurePass123!"
  }'
```

### Test Protected Route
```bash
TOKEN="<your_access_token_from_login>"

curl -X GET http://localhost:8080/api/v1/user/analyse-history \
  -H "Authorization: Bearer $TOKEN"
```

### Test Sign Up
```bash
curl -X POST http://localhost:8080/api/v1/auth/users \
  -H "Content-Type: application/json" \
  -d '{
    "fullname": "New User",
    "username": "newuser",
    "password": "NewPass123!",
    "email": "newuser@example.com"
  }'
```

---

## 🌐 API Documentation

Visit the interactive API documentation:
```
http://localhost:8080/docs
```

This Swagger UI allows you to:
- See all available endpoints
- View request/response schemas
- Test endpoints directly from the browser
- See authorization requirements

---

## 🐛 Troubleshooting

### Issue: 404 Not Found
**Cause**: Wrong endpoint URL  
**Solution**: Use `/api/v1/auth/token` not `/auth/token`

### Issue: 401 Unauthorized
**Cause**: Invalid or missing token  
**Solution**: 
1. Make sure token is valid
2. Include `Authorization: Bearer <token>` header
3. Re-login to get a fresh token

### Issue: 400 Bad Request
**Cause**: Invalid request body or missing fields  
**Solution**: 
1. Check JSON is valid
2. Ensure all required fields are present
3. Check field types match schema

### Issue: User Not Found
**Cause**: Username doesn't exist  
**Solution**:
1. Check username spelling
2. Create user via signup endpoint
3. Use one of the pre-configured test users

### Issue: Invalid Password
**Cause**: Wrong password  
**Solution**: Reset password or create new user

---

## 🔑 Environment Configuration

Your `.env` file has:
- **DATABASE_URL**: Connected to Neon PostgreSQL ✓
- **SECRET_KEY**: Used for JWT token signing
- **OAuth credentials**: Configured for Google & GitHub

**Database Status:**
```
✓ PostgreSQL via Neon
✓ Tables created
✓ Test users created
✓ Ready for authentication
```

---

## 📋 Quick Reference

| Task | Endpoint | Method | Auth |
|------|----------|--------|------|
| Login | `/api/v1/auth/token` | POST | No |
| Sign Up | `/api/v1/auth/users` | POST | No |
| Get History | `/api/v1/user/analyse-history` | GET | Yes |
| Classify Image | `/api/v1/analysis/classify` | POST | Yes |
| Logout | `/api/v1/auth/logout` | GET | No |
| Docs | `/docs` | GET | No |
| Health | `/health` | GET | No |

---

## ✅ Summary

1. **Correct Endpoint**: Use `/api/v1/auth/token` (not `/auth/token`)
2. **Test Credentials**: 
   - Username: `solar-ai`
   - Password: `SuperSecurePass123!`
3. **Database**: Connected to Neon PostgreSQL ✓
4. **Users Created**: Ready to authenticate
5. **Token Usage**: Include in `Authorization: Bearer <token>` header

**You're all set to start testing the API!** 🚀
