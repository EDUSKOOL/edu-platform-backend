from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.models import User, Role
from app.schemas import UserCreate, Token, UserOut
from app.security import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter()

@router.post("/register", response_model=UserOut)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    role_id = None
    if payload.role:
        res = await db.execute(select(Role).where(Role.name == payload.role))
        role = res.scalar_one_or_none()
        if role:
            role_id = role.id
    user = User(email=payload.email, password_hash=hash_password(payload.password), role_id=role_id)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

@router.post("/login", response_model=Token)
async def login(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(User).where(User.email == payload.email))
    user = res.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    role = None
    if user.role_id:
        r = await db.execute(select(Role).where(Role.id == user.role_id))
        ro = r.scalar_one_or_none()
        role = ro.name if ro else None
    token = create_access_token(user.email, role=role)
    return Token(access_token=token)

@router.get("/me", response_model=UserOut)
async def me(current: User = Depends(get_current_user)):
    return current
