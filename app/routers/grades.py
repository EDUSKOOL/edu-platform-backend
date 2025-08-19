from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.models import Grade
from app.schemas import GradeIn, GradeOut

router = APIRouter()

@router.post("/", response_model=GradeOut)
async def create_grade(payload: GradeIn, db: AsyncSession = Depends(get_db)):
    grade = Grade(**payload.dict())
    db.add(grade)
    await db.commit()
    await db.refresh(grade)
    return grade

@router.get("/", response_model=list[GradeOut])
async def list_grades(studentId: int | None = None, db: AsyncSession = Depends(get_db)):
    stmt = select(Grade)
    if studentId:
        stmt = stmt.where(Grade.student_id == studentId)
    res = await db.execute(stmt)
    return res.scalars().all()

@router.put("/{grade_id}", response_model=GradeOut)
async def update_grade(grade_id: int, payload: GradeIn, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Grade).where(Grade.id == grade_id))
    grade = res.scalar_one_or_none()
    if not grade:
        return None
    for k, v in payload.dict().items():
        setattr(grade, k, v)
    await db.commit()
    await db.refresh(grade)
    return grade
