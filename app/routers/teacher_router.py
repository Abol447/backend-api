from datetime import date

from app.core.database import get_db
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user, require_roles
from app.service.teacher_service import teacherService
from app.models.TeacherProfile import TeacherProfile
from app.Schema.teacher import (
    TeacherCreate,
    TeacherRevenueResponse,
    TeacherOut,
    TeacherUpdate,
    TeacherUpdateIn ,
    teacher_register,
)
from app.repositories.base import CRUDBase
from fastapi import APIRouter, Depends, HTTPException, status
from app.routers.student_router import get_student_service
from app.routers.teacher_transaction_router import get_teacher_transaction_service

router = APIRouter(prefix="/teachers", tags=["Teachers"])


def get_teacher_service():
    repo = CRUDBase(TeacherProfile)
    student_service = get_student_service()
    return teacherService(
        repo,
        student_service=student_service,
        transaction_service=get_teacher_transaction_service(),
    )


@router.post("/", response_model=TeacherOut, status_code=status.HTTP_201_CREATED)
def create_teacher(
    teacher_data: teacher_register,
    service: teacherService = Depends(get_teacher_service),
    db: Session = Depends(get_db),
):

    return service.create_teacher(db, teacher_data)


@router.get("/me", response_model=TeacherOut)
def get_teacher(
    service: teacherService = Depends(get_teacher_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles("teacher")),
):
    teacher = service.get_teacher(db, current_user["sub"])

    if teacher is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher not found",
        )

    return teacher


@router.patch("/me", response_model=TeacherOut)
def update_teacher(
    teacher_data: TeacherUpdateIn,
    service: teacherService = Depends(get_teacher_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles("teacher")),
):
    teacher = service.update_teacher(
        db,
        current_user["sub"],
        teacher_data,
    )

    if teacher is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher not found",
        )

    return teacher


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher(
    id: int,
    service: teacherService = Depends(get_teacher_service),
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin")),
):
    deleted = service.delete_teacher(db, id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher not found",
        )
    return {"message": "deleted"}


@router.get("/", response_model=list[TeacherOut])
def get_teachers(
    service: teacherService = Depends(get_teacher_service),
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin")),
):
    return service.get_teachers(db)


@router.get("/me/revenue", response_model=TeacherRevenueResponse)
def get_teacher_revenue(
    start_date: date | None = None,
    end_date: date | None = None,
    service: teacherService = Depends(get_teacher_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles("teacher")),
):
    return service.get_revenue(db, current_user["sub"], start_date, end_date)
