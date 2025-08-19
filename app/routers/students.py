from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.models import Student
from app.schemas import StudentIn, StudentOut
from weasyprint import HTML

router = APIRouter()

@router.post("/", response_model=StudentOut)
async def create_student(payload: StudentIn, db: AsyncSession = Depends(get_db)):
    student = Student(**payload.dict())
    db.add(student)
    await db.commit()
    await db.refresh(student)
    return student

@router.get("/", response_model=list[StudentOut])
async def list_students(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Student))
    return res.scalars().all()

@router.put("/{student_id}", response_model=StudentOut)
async def update_student(student_id: int, payload: StudentIn, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Student).where(Student.id == student_id))
    student = res.scalar_one_or_none()
    if not student:
        return None
    for k, v in payload.dict().items():
        setattr(student, k, v)
    await db.commit()
    await db.refresh(student)
    return student

@router.get("/{student_id}/enrollment.pdf")
async def enrollment_pdf(student_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Student).where(Student.id == student_id))
    student = res.scalar_one_or_none()
    if not student:
        return {"detail": "Not found"}
    html = f"""
    <h1>Enrollment Confirmation</h1>
    <p>Student: {student.name}</p>
    <p>School ID: {student.school_id}</p>
    """
    pdf = HTML(string=html).write_pdf()
    return Response(content=pdf, media_type="application/pdf")
