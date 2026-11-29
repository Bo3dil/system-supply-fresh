from typing import List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from core.database import get_db
from models.user import UserModel
from schemas.user_schema import UserCreate, UserLogin, UserResponse, TokenResponse
from services.auth_service import AuthService

router = APIRouter()
bearer = HTTPBearer()


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
):
    user = db.query(UserModel).filter(UserModel.token == creds.credentials).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or missing token.")
    return user


def require_roles(*roles):
    def checker(user: UserModel = Depends(get_current_user)):
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Permission denied for role: " + user.role)
        return user
    return checker


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    return AuthService.register(db, data)


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = AuthService.login(db, data)
    return TokenResponse(access_token=user.token, role=user.role)


@router.get("/me", response_model=UserResponse)
def me(user: UserModel = Depends(get_current_user)):
    return user


@router.get("/users", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db), user: UserModel = Depends(require_roles("admin"))):
    return db.query(UserModel).all()
