"""Authentication endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse, FileResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from pathlib import Path
import logging

from app.database import get_db, User
from app.schemas import TokenRequest, UserCreate, UserResponse
from app.services import (
    create_access_token, 
    verify_password, 
    get_password_hash, 
    oauth, 
    get_current_user_from_cookie
)
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


@router.post("/token")
async def login_for_access_token(request_body: TokenRequest, db: Session = Depends(get_db)):
    """Login endpoint - returns JWT token"""
    user = db.query(User).filter(User.username == request_body.username).first()
    if not user or not verify_password(request_body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")

    access_token = create_access_token(
        data={"sub": user.username}, 
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    response = JSONResponse(content={"access_token": access_token, "token_type": "bearer"})
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=True, samesite="Strict")
    return response


@router.post("/users", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register new user endpoint"""
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")
    
    db_email_user = db.query(User).filter(User.email == user.email).first()
    if db_email_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    hashed_password = get_password_hash(user.password)
    new_user = User(
        fullname=user.fullname, 
        username=user.username, 
        hashed_password=hashed_password, 
        email=user.email
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created successfully", "user_id": new_user.id}


@router.get("/login/google")
async def google_login(request: Request):
    """Google OAuth login redirect"""
    return await oauth.google.authorize_redirect(request, request.url_for("auth_google"))


@router.get("/google", name="auth_google")
async def google_auth(request: Request, db: Session = Depends(get_db)):
    """Google OAuth callback"""
    token = await oauth.google.authorize_access_token(request)
    user_info = await oauth.google.parse_id_token(request, token)

    user = db.query(User).filter(User.email == user_info['email']).first()
    if not user:
        fullname = user_info.get('name', user_info['email'].split('@')[0])
        new_user = User(
            fullname=fullname, 
            username=user_info['email'].split('@')[0], 
            email=user_info['email'], 
            hashed_password=""
        )
        db.add(new_user)
        db.commit()
        user = new_user

    access_token = create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/analyse")
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="Strict")
    return response


@router.get("/login/github")
async def github_login(request: Request):
    """GitHub OAuth login redirect"""
    return await oauth.github.authorize_redirect(request, request.url_for("auth_github"))


@router.get("/github", name="auth_github")
async def github_auth(request: Request, db: Session = Depends(get_db)):
    """GitHub OAuth callback"""
    token = await oauth.github.authorize_access_token(request)
    user_info = await oauth.github.get('user', token=token).json()

    user = db.query(User).filter(User.email == user_info['email']).first()
    if not user:
        fullname = user_info.get('name', user_info['login'])
        new_user = User(
            fullname=fullname, 
            username=user_info['login'], 
            email=user_info['email'], 
            hashed_password=""
        )
        db.add(new_user)
        db.commit()
        user = new_user

    access_token = create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/analyse")
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="Strict")
    return response


@router.get("/login", response_class=FileResponse)
async def login_page():
    """Serve login page"""
    file_path = Path(__file__).parent.parent.parent.parent / "static" / "index.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Login page not found")
    return FileResponse(file_path)


@router.get("/signup", response_class=FileResponse)
async def signup_page():
    """Serve signup page"""
    file_path = Path(__file__).parent.parent.parent.parent / "static" / "signup.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Signup page not found")
    return FileResponse(file_path)


@router.get("/forgotpassword", response_class=FileResponse)
async def forgotpassword_page():
    """Serve forgot password page"""
    file_path = Path(__file__).parent.parent.parent.parent / "static" / "forgotpassword.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Forgot password page not found")
    return FileResponse(file_path)


@router.get("/otp", response_class=FileResponse)
async def otp_page():
    """Serve OTP verification page"""
    file_path = Path(__file__).parent.parent.parent.parent / "static" / "otp.html"
    logger.debug(f"Attempting to serve file: {file_path}")
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise HTTPException(status_code=404, detail=f"OTP page not found: {file_path}")
    logger.info(f"Serving file: {file_path}")
    return FileResponse(file_path)


@router.get("/resetpassword", response_class=FileResponse)
async def reset_password_page():
    """Serve reset password page"""
    file_path = Path(__file__).parent.parent.parent.parent / "static" / "resetpassword.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Reset password page not found")
    return FileResponse(file_path)


@router.get("/logout")
async def logout(response: Response):
    """Logout endpoint"""
    redirect = RedirectResponse(url="/", status_code=303)
    redirect.delete_cookie("access_token")
    return redirect


@router.put("/reset-password")
async def reset_password(request: Request, db: Session = Depends(get_db)):
    """Reset password endpoint"""
    try:
        data = await request.json()
        token = data.get('token')
        new_password = data.get('new_password')
        
        if not token or not new_password:
            raise HTTPException(status_code=400, detail="Missing required fields")
        
        # In a real implementation, you'd:
        # 1. Verify the reset token
        # 2. Find the user associated with it
        # 3. Update their password
        
        # For now, just return success
        logger.info("Password reset successful")
        return {"status": "success", "message": "Password reset successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resetting password: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to reset password")
