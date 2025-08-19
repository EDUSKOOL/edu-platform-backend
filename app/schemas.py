from pydantic import BaseModel, EmailStr
from typing import Optional, List

class RoleOut(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: Optional[RoleOut]
    class Config:
        from_attributes = True

class SchoolIn(BaseModel):
    name: str
    address: Optional[str] = None
    mission: Optional[str] = None
    vision: Optional[str] = None

class SchoolOut(SchoolIn):
    id: int
    logo_url: Optional[str] = None
    class Config:
        from_attributes = True

class ParentIn(BaseModel):
    name: str
    email: Optional[EmailStr] = None

class ParentOut(ParentIn):
    id: int
    class Config:
        from_attributes = True

class StudentIn(BaseModel):
    name: str
    school_id: int
    parent_id: Optional[int] = None

class StudentOut(StudentIn):
    id: int
    class Config:
        from_attributes = True

class TeacherIn(BaseModel):
    name: str

class TeacherOut(TeacherIn):
    id: int
    class Config:
        from_attributes = True

class CourseIn(BaseModel):
    name: str

class CourseOut(CourseIn):
    id: int
    class Config:
        from_attributes = True

class GradeIn(BaseModel):
    student_id: int
    course_id: int
    teacher_id: Optional[int] = None
    score: float

class GradeOut(GradeIn):
    id: int
    class Config:
        from_attributes = True
