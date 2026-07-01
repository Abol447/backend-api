from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.StudentProfile import StudentProfile
from app.repositories.base import CRUDBase
from app.Schema.student import (
    StudentCreate,
    StudentUpdate,
    StudentOut,
)
from app.service.student_service import StudentService
from app.dependencies.auth import get_current_user , require_roles

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


def get_student_service():
    repo = CRUDBase(StudentProfile)
    return StudentService(repo)


@router.get("/", response_model=list[StudentOut])
def get_students(
    service: StudentService = Depends(get_student_service),
    db: Session = Depends(get_db),
    _: dict =Depends(require_roles("admin"))
):
    return service.get_students(db)


@router.get("/me", response_model=StudentOut  )
def get_student(
    
    service: StudentService = Depends(get_student_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    student = service.get_student(db, current_user["sub"])

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    return student


@router.post(
    "/",
    response_model=StudentOut,
    status_code=status.HTTP_201_CREATED,
)
def create_student(
    student_data: StudentCreate,
    service: StudentService = Depends(get_student_service),
    db: Session = Depends(get_db),
):
    return service.create_student(db, student_data)


@router.put("/me", response_model=StudentOut)
def update_student(
    student_data: StudentUpdate,
    service: StudentService = Depends(get_student_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    student = service.update_student(
        db,
        current_user["sub"],
        student_data,
    )

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    return student


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    service: StudentService = Depends(get_student_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    deleted = service.delete_student(db, current_user["sub"])

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    return