from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.Schema.access import (
    CourseAccessCreate,
    CourseAccessUpdate,
    CourseAccessResponse,
    FreeAccessResponse,
    TeacherStudentAccessResponse,
)
from app.service.accsess_service import AccessService
from app.dependencies.auth import get_current_user, require_roles
from app.repositories.access_repository import AccessRepository
from app.routers.course_router import get_course_service


router = APIRouter(
    prefix="/access",
    tags=["Course Access"],
)


def get_access_service():
    repo = AccessRepository()
    return AccessService(repo, get_course_service())


@router.post("/courses/{course_id}/free", response_model=FreeAccessResponse)
def get_free_access(
    course_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: AccessService = Depends(get_access_service),
):
    return service.get_free_access(db, int(user["sub"]), course_id)


@router.get("/teacher/me/students", response_model=list[TeacherStudentAccessResponse])
def get_teacher_students(
    course_id: int | None = None,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
    teacher: dict = Depends(require_roles("teacher")),
):
    return service.get_teacher_students(db, int(teacher["sub"]), course_id)


@router.post("/", response_model=CourseAccessResponse)
def create_access(
    access_data: CourseAccessCreate,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
    # _: dict = Depends(require_roles(["admin"])),
):
    return service.create_access(db, access_data)


@router.get("/", response_model=list[CourseAccessResponse])
def get_accesses(
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
):
    return service.get_accesses(db)


@router.get("/{access_id}", response_model=CourseAccessResponse)
def get_access(
    access_id: int,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
):
    return service.get_access(db, access_id)


@router.put("/{access_id}", response_model=CourseAccessResponse)
def update_access(
    access_id: int,
    access_data: CourseAccessUpdate,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
    # _: dict = Depends(require_roles(["admin"])),
):
    return service.update_access(db, access_id, access_data)


@router.delete("/{access_id}", response_model=CourseAccessResponse)
def delete_access(
    access_id: int,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
    # _: dict = Depends(require_roles(["admin"])),
):
    return service.delete_access(db, access_id)
