from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.models import School
from app.schemas import SchoolIn, SchoolOut
from app.security import require_roles
from app.utils.s3 import upload_fileobj

router = APIRouter()

@router.post("/", response_model=SchoolOut, dependencies=[Depends(require_roles("admin"))])
async def create_school(payload: SchoolIn, db: AsyncSession = Depends(get_db)):
    school = School(**payload.dict())
    db.add(school)
    await db.commit()
    await db.refresh(school)
    return school

@router.get("/{school_id}", response_model=SchoolOut)
async def get_school(school_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(School).where(School.id == school_id))
    school = res.scalar_one_or_none()
    return school

@router.put("/{school_id}", response_model=SchoolOut, dependencies=[Depends(require_roles("admin"))])
async def update_school(school_id: int, payload: SchoolIn, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(School).where(School.id == school_id))
    school = res.scalar_one_or_none()
    if not school:
        return None
    for k, v in payload.dict().items():
        setattr(school, k, v)
    await db.commit()
    await db.refresh(school)
    return school

@router.post("/{school_id}/logo", response_model=SchoolOut, dependencies=[Depends(require_roles("admin"))])
async def upload_logo(school_id: int, file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    # Upload to S3 if configured, otherwise set placeholder URL
    res = await db.execute(select(School).where(School.id == school_id))
    school = res.scalar_one_or_none()
    if not school:
        return None
    # try S3
    file.file.seek(0)
    url = upload_fileobj(file.file, f"schools/{school_id}/logo-{file.filename}")
    school.logo_url = url or f"https://example.com/{file.filename}"
    await db.commit()
    await db.refresh(school)
    return school
