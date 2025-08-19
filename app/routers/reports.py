from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.models import Student, Grade

router = APIRouter()

@router.get("/students")
async def report_students(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Student))
    data = [{"id": s.id, "name": s.name, "school_id": s.school_id} for s in res.scalars().all()]
    return data

@router.get("/grades")
async def report_grades(course_id: int | None = None, grade_level: int | None = None, db: AsyncSession = Depends(get_db)):
    # Simplified: ignoring filters for now
    res = await db.execute(select(Grade))
    data = [{"id": g.id, "student_id": g.student_id, "course_id": g.course_id, "score": g.score} for g in res.scalars().all()]
    return data
