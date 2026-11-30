from fastapi import Depends, APIRouter
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.Schema.course import CourseResponse, CoursePublished
from app.Schema.request import (
    CoursePublicationRequestResponse,
    RequestStatus,
    RequestType,
    TeacherRequestCreate,
    TeacherRequestResponse,
)
from app.service.course_service import CourseService
from app.routers.course_router import get_course_service
from app.routers.teacher_req_router import get_request_service
from app.service.teacher_request_service import TeacherRequestService
from app.dependencies.auth import require_roles

router = APIRouter(prefix="/admin/course", tags=["admin"])


@router.get("courses", response_model=list[CourseResponse])
@router.get("/courses", response_model=list[CourseResponse])
def get_courses(
    db: Session = Depends(get_db),
    service: CourseService = Depends(get_course_service),
    user: dict = Depends(require_roles("admin")),
):
    return service.get_all_corses(db=db, admin_id=user["sub"])


@router.get("/publish-requests", response_model=list[CoursePublicationRequestResponse])
def list_publish_requests(
    status: RequestStatus | None = None,
    db: Session = Depends(get_db),
    service: TeacherRequestService = Depends(get_request_service),
    _: dict = Depends(require_roles("admin")),
):
    return service.get_publish_requests(db, status)


@router.post("/published", response_model=TeacherRequestResponse)
def publish(
    course: CoursePublished,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("teacher")),
    service: TeacherRequestService = Depends(get_request_service),
):
    return service.create_req(
        db,
        TeacherRequestCreate(
            course_id=course.course_id,
            request_type=RequestType.PUBLISH_COURSE,
        ),
        int(user["sub"]),
    )
