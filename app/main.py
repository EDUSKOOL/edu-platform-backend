from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import engine
from app.core.db import Base
from app.models import Role

from app.routers import auth, schools, students, grades, reports

app = FastAPI(title="EDU Platform API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Seed default roles
    from app.core.db import AsyncSessionLocal  # local import to avoid circular
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        for name in ["admin", "teacher", "student"]:
            res = await session.execute(select(Role).where(Role.name == name))
            if not res.scalar_one_or_none():
                session.add(Role(name=name))
        await session.commit()

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(schools.router, prefix="/schools", tags=["schools"])
app.include_router(students.router, prefix="/students", tags=["students"])
app.include_router(grades.router, prefix="/grades", tags=["grades"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])

@app.get("/")
async def read_root():
    return {"status": "ok"}
