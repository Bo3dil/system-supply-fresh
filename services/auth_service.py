import hashlib
import hmac
import secrets

from sqlalchemy.orm import Session
from fastapi import HTTPException

from models.user import UserModel
from schemas.user_schema import UserCreate, UserLogin


class AuthService:

    @staticmethod
    def hash_password(password: str, salt: str = None) -> str:
        if salt is None:
            salt = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000).hex()
        return salt + "$" + digest

    @staticmethod
    def verify_password(password: str, stored: str) -> bool:
        salt = stored.split("$")[0]
        return hmac.compare_digest(AuthService.hash_password(password, salt), stored)

    @staticmethod
    def register(db: Session, data: UserCreate):
        existing = db.query(UserModel).filter(UserModel.username == data.username).first()
        if existing:
            raise HTTPException(status_code=400, detail="Username already taken.")
        user = UserModel(
            username=data.username,
            password_hash=AuthService.hash_password(data.password),
            role=data.role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login(db: Session, data: UserLogin):
        user = db.query(UserModel).filter(UserModel.username == data.username).first()
        if not user or not AuthService.verify_password(data.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid username or password.")
        user.token = secrets.token_urlsafe(32)
        db.commit()
        db.refresh(user)
        return user
