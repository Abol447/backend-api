from fastapi import Depends, APIRouter
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.Schema.course import CourseResponse, CoursePublished
from app.service.course_service import CourseService
from app.routers.course_router import get_course_service
from app.dependencies.auth import require_roles

router = APIRouter(prefix="/admin/course", tags=["admin"])


@router.get("courses", response_model=list[CourseResponse])
def get_courses(
    db: Session = Depends(get_db),
    service: CourseService = Depends(get_course_service),
    user: dict = Depends(require_roles("admin")),
):
    return service.get_all_corses(db=db, admin_id=user["sub"])


@router.post("/published", response_model=CourseResponse)
def publish(
    course: CoursePublished,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("teacher")),
    service: CourseService = Depends(get_course_service),
):
    return service.publish_course(course_data=course, db=db, user_id=int(user["sub"]))
