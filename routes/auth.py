from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse, FileResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, constr
from sqlalchemy.orm import Session
from datetime import timedelta
from database.models import User
from database.session import get_db
from services.auth import create_access_token, verify_password, get_password_hash, oauth, get_current_user_from_cookie
from config.settings import settings
from pathlib import Path
import logging

router = APIRouter(prefix="/auth", tags=["auth"])

class TokenRequest(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    fullname: constr(min_length=3, max_length=100)
    username: constr(min_length=3, max_length=50)
    password: constr(min_length=8)
    email: EmailStr

logger = logging.getLogger(__name__)


@router.post("/token")
async def login_for_access_token(request_body: TokenRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == request_body.username).first()
    if not user or not verify_password(request_body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")

    access_token = create_access_token(data={"sub": user.username}, expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    response = JSONResponse(content={"access_token": access_token, "token_type": "bearer"})
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=True, samesite="Strict")
    return response

@router.post("/users", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")
    db_email_user = db.query(User).filter(User.email == user.email).first()
    if db_email_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    hashed_password = get_password_hash(user.password)
    new_user = User(fullname=user.fullname, username=user.username, hashed_password=hashed_password, email=user.email)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created successfully", "user_id": new_user.id}

@router.get("/login/google")
async def google_login(request: Request):
    return await oauth.google.authorize_redirect(request, request.url_for("auth_google"))

@router.get("/google", name="auth_google")
async def google_auth(request: Request, db: Session = Depends(get_db)):
    token = await oauth.google.authorize_access_token(request)
    user_info = await oauth.google.parse_id_token(request, token)

    user = db.query(User).filter(User.email == user_info['email']).first()
    if not user:
        fullname = user_info.get('name', user_info['email'].split('@')[0])
        new_user = User(fullname=fullname, username=user_info['email'].split('@')[0], email=user_info['email'], hashed_password="")
        db.add(new_user)
        db.commit()
        user = new_user

    access_token = create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/static/analyse.html")  # Updated redirect
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="Strict")
    return response

@router.get("/login/github")
async def github_login(request: Request):
    return await oauth.github.authorize_redirect(request, request.url_for("auth_github"))

@router.get("/github", name="auth_github")
async def github_auth(request: Request, db: Session = Depends(get_db)):
    token = await oauth.github.authorize_access_token(request)
    user_info = await oauth.github.get('user', token=token).json()

    user = db.query(User).filter(User.email == user_info['email']).first()
    if not user:
        fullname = user_info.get('name', user_info['login'])
        new_user = User(fullname=fullname, username=user_info['login'], email=user_info['email'], hashed_password="")
        db.add(new_user)
        db.commit()
        user = new_user

    access_token = create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/static/analyse.html")  # Updated redirect
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="Strict")
    return response

@router.get("/login", response_class=FileResponse)
async def login_page():
    file_path = Path(__file__).parent.parent / "static" / "index.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Login page not found")
    return FileResponse(file_path)

@router.get("/signup", response_class=FileResponse)
async def signup_page():
    file_path = Path(__file__).parent.parent / "static" / "signup.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Signup page not found")
    return FileResponse(file_path)

@router.get("/forgotpassword", response_class=FileResponse)
async def forgotpassword_page():
    file_path = Path(__file__).parent.parent / "static" / "forgotpassword.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Forgot password page not found")
    return FileResponse(file_path)

@router.get("/otp", response_class=FileResponse)
async def otp_page():
    file_path = Path(__file__).parent.parent / "static" / "otp.html"
    logger.debug(f"Attempting to serve file: {file_path}")
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        raise HTTPException(status_code=404, detail=f"OTP page not found: {file_path}")
    logger.info(f"Serving file: {file_path}")
    return FileResponse(file_path)

@router.get("/resetpassword", response_class=FileResponse)
async def reset_password_page():
    file_path = Path(__file__).parent.parent / "static" / "resetpassword.html"
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Reset password page not found")
    return FileResponse(file_path)

# @router.get("/logout")
# async def logout(response: Response):
#     response.delete_cookie("access_token")
#     return {"message": "Logged out"}

@router.get("/logout")
async def logout(response: Response):
    redirect = RedirectResponse(url="/", status_code=303)
    redirect.delete_cookie("access_token")
    return redirect