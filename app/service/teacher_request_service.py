from sqlalchemy import select
from app.models.TeacherProfile import TeacherProfile
from app.models.course import Course, CourseStatus
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from datetime import datetime, timezone

from app.repositories.base import CRUDBase
from app.models.TeacherRequest import TeacherRequest
from app.Schema.request import (
    RequestStatus,
    RequestType,
    TeacherRequestCreate,
    TeacherRequestReview,
)
from app.service.notification_service import (
    NotificationService,
    NotificationEventType,
    NotificationCreate,
)
from app.service.teacher_service import teacherService
from app.exceptions import (
    BadRequestException,
    NotFoundException,
    InternalServerException,
)

import logging

logger = logging.getLogger(__name__)


class TeacherRequestService:
    def __init__(
        self,
        repo: CRUDBase[TeacherRequest, TeacherRequestCreate],
        teacher_service: teacherService,
        notif_service: NotificationService,
    ):
        self.repo = repo
        self.teacher_service = teacher_service
        self.notif = notif_service

    def create_req(self, db: Session, data: TeacherRequestCreate, user_id: int):
        try:
            teacher = self.teacher_service.get_teacher(db, user_id)
            if teacher is None:
                raise NotFoundException(
                    f"there isn't any teacher with this  user_id {user_id}"
                )
            if data.request_type == RequestType.VERIFY_TEACHER:
                teacher = db.scalar(
                    select(TeacherProfile)
                    .where(TeacherProfile.id == teacher.id)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
                if teacher.is_verified:
                    raise BadRequestException("Teacher is already verified")
                if data.course_id is not None:
                    raise BadRequestException("Verification is for the teacher profile")
                pending = db.scalar(
                    select(TeacherRequest.id)
                    .where(
                        TeacherRequest.teacher_id == user_id,
                        TeacherRequest.request_type == RequestType.VERIFY_TEACHER,
                        TeacherRequest.status == RequestStatus.PENDING,
                    )
                    .limit(1)
                    .with_for_update()
                )
                if pending is not None:
                    raise BadRequestException("Verification request is already pending")
            elif data.request_type == RequestType.PUBLISH_COURSE:
                teacher = db.scalar(
                    select(TeacherProfile)
                    .where(TeacherProfile.id == teacher.id)
                    .with_for_update()
                    .execution_options(populate_existing=True)
                )
                if not teacher.is_verified:
                    raise HTTPException(
                        status_code=403,
                        detail="برای انتشار دوره، ابتدا باید هویت مدرس تأیید شود. درخواست تأیید هویت خود را ثبت کنید.",
                    )
                if data.course_id is None:
                    raise BadRequestException("شناسه دوره الزامی است")
                course = db.scalar(
                    select(Course)
                    .where(Course.id == data.course_id, Course.teacher_id == teacher.id)
                    .with_for_update()
                )
                if course is None:
                    raise NotFoundException("course")
                if course.status != CourseStatus.draft:
                    raise BadRequestException(
                        "فقط دوره پیش‌نویس قابل ارسال برای انتشار است"
                    )
                pending = db.scalar(
                    select(TeacherRequest.id).where(
                        TeacherRequest.course_id == course.id,
                        TeacherRequest.request_type == RequestType.PUBLISH_COURSE,
                        TeacherRequest.status == RequestStatus.PENDING,
                    )
                )
                if pending is not None:
                    raise BadRequestException(
                        "درخواست انتشار این دوره در انتظار بررسی است"
                    )
            req = self.repo.create(
                db, data.model_copy(update={"teacher_id": user_id}), auto_commit=False
            )
            notif = self.notif.create_req(
                db,
                NotificationCreate(
                    req_id=req.id,
                    event_type=NotificationEventType.REQUEST_CREATED,
                ),
            )
            db.commit()
            logger.info(f"request create with id {req.id}")
            return req
        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logger.exception("can't create teacherRequest")
            raise InternalServerException("can't create teacherRequest")

    def get_req_by_id(self, db: Session, req_id: int):
        try:
            req = self.repo.get(db, id=req_id)

            if req is None:
                raise NotFoundException(
                    f"there isn't any request with this id {req_id}"
                )

            return req

        except HTTPException:
            raise
        except Exception:
            logger.exception("can't get teacherRequest")
            raise InternalServerException("can't get teacherRequest")

    def get_all_requests(self, db: Session, request_type: RequestType | None = None):
        try:
            requests = (
                self.repo.filter_by(db, request_type=request_type)
                if request_type is not None
                else self.repo.get_all(db)
            )

            return requests

        except HTTPException:
            raise
        except Exception:
            logger.exception("can't get all teacherRequests")
            raise InternalServerException("can't get all teacherRequests")

    def get_teacher_requests(self, db: Session, user_id: int):
        try:
            teacher = self.teacher_service.get_teacher(db, user_id)

            if teacher is None:
                raise NotFoundException(
                    f"there isn't any teacher with this user_id {user_id}"
                )

            requests = self.repo.filter_by(db, teacher_id=user_id)

            return requests

        except HTTPException:
            raise
        except Exception:
            logger.exception("can't get teacher requests")
            raise InternalServerException("can't get teacher requests")

    def get_requests_by_status(self, db: Session, status: RequestStatus):
        try:
            requests = self.repo.filter_by(db, status=status)

            return requests

        except HTTPException:
            raise
        except Exception:
            logger.exception("can't get requests by status")
            raise InternalServerException("can't get requests by status")

    def get_publish_requests(
        self, db: Session, status: RequestStatus | None = None
    ) -> list[TeacherRequest]:
        try:
            query = (
                db.query(TeacherRequest)
                .options(joinedload(TeacherRequest.course))
                .filter(TeacherRequest.request_type == RequestType.PUBLISH_COURSE)
            )
            if status is not None:
                query = query.filter(TeacherRequest.status == status)
            return query.order_by(
                TeacherRequest.created_at.desc(), TeacherRequest.id.desc()
            ).all()
        except Exception:
            logger.exception("failed to list publication requests")
            raise InternalServerException("failed to list publication requests")

    def approve_course_publication(self, db: Session, course_id: int, admin_id: int):
        request_id = db.scalar(
            select(TeacherRequest.id)
            .where(
                TeacherRequest.course_id == course_id,
                TeacherRequest.request_type == RequestType.PUBLISH_COURSE,
                TeacherRequest.status == RequestStatus.PENDING,
            )
            .order_by(TeacherRequest.id.desc())
            .limit(1)
        )
        if request_id is None:
            raise NotFoundException("Pending publication request")

        return self.review_request(
            db,
            TeacherRequestReview(id=request_id, status=RequestStatus.APPROVED),
            admin_id,
        )

    def review_request(self, db: Session, review: TeacherRequestReview, user_id: int):
        try:
            req = db.scalar(
                select(TeacherRequest)
                .where(TeacherRequest.id == review.id)
                .with_for_update()
            )
            if req is None:
                raise NotFoundException("Teacher request")
            if req.status != RequestStatus.PENDING:
                raise BadRequestException("Request has already been reviewed")
            if review.status not in (RequestStatus.APPROVED, RequestStatus.REJECTED):
                raise BadRequestException("Invalid review status")

            if (
                req.request_type == RequestType.VERIFY_TEACHER
                and review.status == RequestStatus.APPROVED
            ):
                teacher = db.scalar(
                    select(TeacherProfile).where(
                        TeacherProfile.user_id == req.teacher_id
                    )
                )
                if teacher is None:
                    raise NotFoundException("Teacher")
                teacher.is_verified = True

            if (
                req.request_type == RequestType.PUBLISH_COURSE
                and review.status == RequestStatus.APPROVED
            ):
                course = db.scalar(
                    select(Course).where(Course.id == req.course_id).with_for_update()
                )
                if course is None or course.teacher.user_id != req.teacher_id:
                    raise NotFoundException("course")
                if not course.teacher.is_verified:
                    raise BadRequestException("هویت مدرس تأیید نشده است")
                if course.status != CourseStatus.draft:
                    raise BadRequestException("دوره دیگر در وضعیت پیش‌نویس نیست")
                course.status = CourseStatus.published

            req.status = review.status
            req.reviewed_by = user_id
            req.reviewed_at = datetime.now(timezone.utc).replace(tzinfo=None)
            req.admin_message = review.admin_message
            db.commit()
            return req
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to review teacher request")
            raise InternalServerException("Failed to review teacher request") from exc

    def delete_request(self, db: Session, req_id: int):
        try:
            req = db.scalar(
                select(TeacherRequest)
                .where(TeacherRequest.id == req_id)
                .with_for_update()
            )
            if req is None:
                raise NotFoundException("Teacher request")
            if req.status != RequestStatus.PENDING:
                raise BadRequestException("Cannot delete a reviewed request")
            db.delete(req)
            db.commit()
            return {"message": "request deleted successfully"}
        except HTTPException:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to delete teacher request")
            raise InternalServerException("Failed to delete teacher request") from exc
