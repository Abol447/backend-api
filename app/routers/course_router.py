from app.core.database import get_db
from app.dependencies.auth import get_current_user_optional
from app.models.course import Course
from app.repositories.course_repository import CourseRepository
from app.service.course_service import CourseService
from app.Schema.course import (
    CourseCreate,
    CourseDetailOut,
    CourseUpdate,
    CourseResponse,
    CoursePublished ,
    MyCourseResponse,
)

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session
from app.Schema.common.pagination import PaginatedResponse
from app.dependencies.auth import get_current_user, require_roles
from app.Schema.course_filter import CourseListResponse, CourseFilter
from app.models.course_access import CourseAccess
from app.repositories.base import CRUDBase
from app.routers.teacher_router import get_teacher_service

router = APIRouter(prefix="/course", tags=["course"])


def get_course_service():
    repo = CourseRepository()
    teacher = get_teacher_service()
    access_repo = CRUDBase(CourseAccess)
    return CourseService(teacher, repo, access_repo=access_repo)


@router.post("/", response_model=CourseResponse)
def create_course(
    course_data: CourseCreate = Depends(CourseCreate.as_form),
    banner_file: UploadFile = File(None),
    trailer_file: UploadFile = File(None),
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("teacher")),
    service: CourseService = Depends(get_course_service),
):
    return service.create_course(
        db, course_data, banner_file, trailer_file, user["sub"]
    )


@router.put("/{id}", response_model=CourseResponse)
def update_course(
    id: int,
    course_data: CourseUpdate = Depends(CourseUpdate.as_form),
    banner_file: UploadFile = File(None),
    trailer_file: UploadFile = File(None),
    _: dict = Depends(require_roles(*["teacher"])),
    service: CourseService = Depends(get_course_service),
    db: Session = Depends(get_db),
):
    return service.update_course(db, id, course_data, banner_file, trailer_file)


@router.get("/me/courses", response_model=list[MyCourseResponse])
def get_my_courses(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    service: CourseService = Depends(get_course_service),
):
    return service.get_my_course(db, user["sub"])


@router.get("/{id}", response_model=CourseDetailOut)
def get_course(
    id: int,
    service: CourseService = Depends(get_course_service),
    db: Session = Depends(get_db),
):
    return service.get_course(db, id)


@router.get("", response_model=PaginatedResponse[CourseListResponse])
def get_courses(
    service: CourseService = Depends(get_course_service),
    filters: CourseFilter = Depends(),
    db: Session = Depends(get_db),
):
    return service.get_courses(db, filters)


@router.delete("/id", response_model=CourseResponse)
def delete_course(
    id: int,
    service: CourseService = Depends(get_course_service),
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles(*["teacher", "admin"])),
):
    return service.delete_course(db, id)


@router.get("/teacher/me", response_model=list[CourseResponse])
def get_teacher_courses(
    service: CourseService = Depends(get_course_service),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.get_by_teacher_id(db, user["sub"])


@router.get("/category/category_id", response_model=list[CourseResponse])
def get_teacher_courses(
    category_id: int,
    service: CourseService = Depends(get_course_service),
    db: Session = Depends(get_db),
):
    return service.get_by_teacher_id(db, category_id)


@router.get("/{course_id}/access", response_model=bool)
def have_access(
    course_id: int,
    db: Session = Depends(get_db),
    service: CourseService = Depends(get_course_service),
    user: dict = Depends(get_current_user_optional),
):
    if user is None:
        return False
    return service.have_access(db, course_id, int(user["sub"]))

@router.post("/published" , response_model=CourseResponse)
def publish (
    course : CoursePublished , 
    db :Session = Depends(get_db) , 
    service : CourseService = Depends(get_course_service)
):
    return service.publish_course(course_data=course , db=db)