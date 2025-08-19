from datetime import datetime, timedelta
from typing import Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import settings
from app.core.db import get_db
from app.models import User, Role

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return pwd_context.verify(password, hashed)


def create_access_token(subject: str, role: Optional[str] = None) -> str:
    expire = datetime.utcnow() + timedelta(seconds=settings.jwt_expires)
    to_encode = {"sub": subject, "exp": expire, "role": role}
    return jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_alg)


async def get_current_user(db: AsyncSession = Depends(get_db), token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_alg])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise credentials_exception
    return user


def require_roles(*roles: str):
    async def dependency(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
        if not user.role_id:
            raise HTTPException(status_code=403, detail="Forbidden")
        result = await db.execute(select(Role).where(Role.id == user.role_id))
        r = result.scalar_one_or_none()
        if not r or r.name not in roles:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return dependency
