from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.TeacherRequest import TeacherRequest
from app.Schema.request import (
    TeacherRequestCreate,
    TeacherRequestReview,
    TeacherRequestResponse,
    CoursePublicationRequestResponse,
    RequestType,
    RequestStatus,
)
from app.service.teacher_request_service import TeacherRequestService
from app.routers.teacher_router import get_teacher_service
from app.repositories.base import CRUDBase
from app.exceptions import (
    BadRequestException,
    NotFoundException,
    InternalServerException,
)
from app.routers.notification_router import get_notification_service

from app.dependencies.auth import require_roles

import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/teacher-requests", tags=["Teacher Requests"])


repo = CRUDBase(TeacherRequest)


def get_request_service(teacher_service=Depends(get_teacher_service)):
    return TeacherRequestService(
        repo=repo,
        teacher_service=teacher_service,
        notif_service=get_notification_service(),
    )


@router.post(
    "/publish/{course_id}",
    status_code=status.HTTP_201_CREATED,
    response_model=TeacherRequestResponse,
)
def request_course_publication(
    course_id: int,
    db: Session = Depends(get_db),
    service: TeacherRequestService = Depends(get_request_service),
    user: dict = Depends(require_roles("teacher")),
):
    return service.create_req(
        db,
        TeacherRequestCreate(
            course_id=course_id, request_type=RequestType.PUBLISH_COURSE
        ),
        int(user["sub"]),
    )


def check_admin(user: dict):
    if user.get("role") != "admin":
        raise BadRequestException("you don't have permission")


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_request(
    data: TeacherRequestCreate,
    db: Session = Depends(get_db),
    service: TeacherRequestService = Depends(get_request_service),
    user: dict = Depends(require_roles("teacher")),
):
    return service.create_req(db, data, int(user["sub"]))


@router.get("/me")
def get_my_requests(
    service: TeacherRequestService = Depends(get_request_service),
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("teacher")),
):
    return service.get_teacher_requests(db, int(user["sub"]))


@router.get("/admin/all", response_model=list[CoursePublicationRequestResponse])
def get_all_requests(
    request_type: RequestType | None = None,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin")),
    service: TeacherRequestService = Depends(get_request_service),
):
    check_admin(user)

    return service.get_all_requests(db, request_type)


@router.get("/admin/status/{request_status}")
def get_requests_by_status(
    request_status: RequestStatus,
    service: TeacherRequestService = Depends(get_request_service),
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin")),
):
    check_admin(user)

    return service.get_requests_by_status(db, request_status)


@router.get("/{req_id}")
def get_request_by_id(
    req_id: int,
    service: TeacherRequestService = Depends(get_request_service),
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin", "teacher")),
):
    req = service.get_req_by_id(db, req_id)
    if user["role"] != "admin" and req.teacher_id != int(user["sub"]):
        raise NotFoundException("Teacher request")
    return req


@router.put("/admin/review")
def review_request(
    review: TeacherRequestReview,
    service: TeacherRequestService = Depends(get_request_service),
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin")),
):
    check_admin(user)

    return service.review_request(db, review, int(user["sub"]))


@router.delete("/admin/{req_id}")
def delete_request(
    req_id: int,
    service: TeacherRequestService = Depends(get_request_service),
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin")),
):
    check_admin(user)

    return service.delete_request(db, req_id)
