# Quick cURL Commands for Testing

## Login - Get Access Token

```bash
curl -X POST http://localhost:8080/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{
    "username": "solar-ai",
    "password": "SuperSecurePass123!"
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

## Save Token to Variable (for reuse)

```bash
TOKEN=$(curl -s -X POST http://localhost:8080/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username":"solar-ai","password":"SuperSecurePass123!"}' \
  | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

echo "Token: $TOKEN"
```

## Get User Analysis History (Protected)

```bash
TOKEN="<your_access_token_here>"

curl -X GET http://localhost:8080/api/v1/user/analyse-history \
  -H "Authorization: Bearer $TOKEN"
```

## Sign Up - Create New User

```bash
curl -X POST http://localhost:8080/api/v1/auth/users \
  -H "Content-Type: application/json" \
  -d '{
    "fullname": "New User",
    "username": "newuser",
    "password": "NewPassword123!",
    "email": "newuser@example.com"
  }'
```

## Test Health Check

```bash
curl http://localhost:8080/health
```

## Access Swagger UI Documentation

```bash
# Open in browser
http://localhost:8080/docs

# Or use curl to see available endpoints
curl http://localhost:8080/docs
```

## Upload Image for Classification (Protected)

```bash
TOKEN="<your_access_token_here>"

curl -X POST http://localhost:8080/api/v1/analysis/classify \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/path/to/image.jpg"
```

## Logout

```bash
curl -X GET http://localhost:8080/api/v1/auth/logout
```

---

## Complete Testing Workflow

```bash
# 1. Start the application in another terminal
python main.py

# 2. Wait for "Uvicorn running on http://0.0.0.0:8080"

# 3. Test health
curl http://localhost:8080/health

# 4. Login and get token
TOKEN=$(curl -s -X POST http://localhost:8080/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username":"solar-ai","password":"SuperSecurePass123!"}' \
  | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

echo "Got token: ${TOKEN:0:50}..."

# 5. Test protected route
curl -X GET http://localhost:8080/api/v1/user/analyse-history \
  -H "Authorization: Bearer $TOKEN"

# 6. Create new user
curl -X POST http://localhost:8080/api/v1/auth/users \
  -H "Content-Type: application/json" \
  -d '{
    "fullname": "Test User",
    "username": "testuser123",
    "password": "Test@123456",
    "email": "testuser123@example.com"
  }'

# 7. Login with new user
NEW_TOKEN=$(curl -s -X POST http://localhost:8080/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser123","password":"Test@123456"}' \
  | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

echo "New token: ${NEW_TOKEN:0:50}..."
```

---

## Key Points

✅ **Correct Endpoint**: Always use `/api/v1/auth/token`  
✅ **Include Token**: Use `Authorization: Bearer <token>` header for protected routes  
✅ **Content Type**: Use `Content-Type: application/json` for JSON payloads  
✅ **Test Users**: Pre-configured credentials available  

---

## Error Debugging

### 404 Not Found
```bash
# WRONG (missing /api/v1)
curl -X POST http://localhost:8080/auth/token ...

# RIGHT
curl -X POST http://localhost:8080/api/v1/auth/token ...
```

### 401 Unauthorized
```bash
# Missing or invalid token
# Solution: Include valid bearer token in Authorization header
curl -X GET http://localhost:8080/api/v1/user/analyse-history \
  -H "Authorization: Bearer <valid_token>"
```

### 400 Bad Request
```bash
# Invalid JSON or missing fields
# Check that all required fields are present:
# - username (string, required)
# - password (string, required)
# - email (string for signup, required)
# - fullname (string for signup, required)
```

---

## Documentation Files

- **AUTH_GUIDE.md** - Complete authentication reference
- **README_NEW.md** - Full project documentation
- **START_HERE.md** - Quick start guide
- **MIGRATION_GUIDE.md** - Structure explanation

---

Ready to test! 🚀
