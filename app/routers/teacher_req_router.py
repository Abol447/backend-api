from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.TeacherRequest import TeacherRequest
from app.Schema.request import (
    TeacherRequestCreate,
    TeacherRequestReview,
    RequestStatus,
)
from app.service.teacher_request_service import TeacherRequestService
from app.service.teacher_service import teacherService
from app.repositories.base import CRUDBase
from app.exceptions import (
    BadRequestException,
    NotFoundException,
    InternalServerException,
)

from app.dependencies.auth import require_roles

import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/teacher-requests", tags=["Teacher Requests"])


repo = CRUDBase(TeacherRequest)

service = TeacherRequestService(repo=repo, teacher_service=teacherService)


def check_admin(user: dict):
    if user.get("role") != "admin":
        raise BadRequestException("you don't have permission")


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_request(
    data: TeacherRequestCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("teacher")),
):
    return service.create_req(db, data, int(user["sub"]))


@router.get("/me")
def get_my_requests(
    db: Session = Depends(get_db), user: dict = Depends(require_roles("teacher"))
):
    return service.get_teacher_requests(db, int(user["sub"]))


@router.get("/admin/all")
def get_all_requests(
    db: Session = Depends(get_db), user: dict = Depends(require_roles("admin"))
):
    check_admin(user)

    return service.get_all_requests(db)


@router.get("/admin/status/{request_status}")
def get_requests_by_status(
    request_status: RequestStatus,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin")),
):
    check_admin(user)

    return service.get_requests_by_status(db, request_status)


@router.get("/{req_id}")
def get_request_by_id(
    req_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles(["admin", "teacher"])),
):
    return service.get_req_by_id(db, req_id)


@router.put("/admin/review")
def review_request(
    review: TeacherRequestReview,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin")),
):
    check_admin(user)

    return service.review_request(db, review, int(user["sub"]))


@router.delete("/admin/{req_id}")
def delete_request(
    req_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(require_roles("admin")),
):
    check_admin(user)

    return service.delete_request(db, req_id)
