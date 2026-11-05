from sqlalchemy.orm import Session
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
    ):
        self.repo = repo
        self.teacher_service = teacher_service

    def create_req(self, db: Session, data: TeacherRequestCreate, user_id: int):
        try:
            teacher = self.teacher_service.get_teacher_by_user_id(db, user_id)
            if teacher is None:
                raise NotFoundException(
                    f"there isn't any teacher with this  user_id {user_id}"
                )
            data.teacher_id = teacher.id
            req = self.repo.create(db, data)
            logger.info(f"request create with id {req.id}")
            return req
        except HTTPException:
            raise
        except Exception as e:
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

    def get_all_requests(self, db: Session):
        try:
            requests = self.repo.get_all(db)

            return requests

        except HTTPException:
            raise
        except Exception:
            logger.exception("can't get all teacherRequests")
            raise InternalServerException("can't get all teacherRequests")

    def get_teacher_requests(self, db: Session, user_id: int):
        try:
            teacher = self.teacher_service.get_teacher_by_user_id(db, user_id)

            if teacher is None:
                raise NotFoundException(
                    f"there isn't any teacher with this user_id {user_id}"
                )

            requests = self.repo.filter_by(db, teacher_id=teacher.id)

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

    from datetime import datetime, timezone

    def review_request(self, db: Session, review: TeacherRequestReview, user_id: int):
        try:
            req = self.repo.get(db, id=review.id)

            if req is None:
                raise NotFoundException(
                    f"there isn't any request with this id {review.id}"
                )

            # وضعیت فعلی درخواست در دیتابیس
            if req.status != RequestStatus.PENDING.value:
                raise BadRequestException("this request has already been reviewed")

            # وضعیت جدیدی که ادمین می‌فرستد
            if review.status not in (
                RequestStatus.APPROVED.value,
                RequestStatus.REJECTED.value,
            ):
                raise BadRequestException("invalid request status")

            update_data = {
                "status": review.status,
                "reviewed_by": user_id,
                "reviewed_at": datetime.now(timezone.utc),
                "admin_message": review.admin_message,
            }

            updated_req = self.repo.update(db, db_obj=req, obj_in=update_data)
            logger.info(f"request {review.id} reviewed by admin {user_id}")
            return updated_req

        except HTTPException:
            raise
        except Exception as e:
            logger.exception("can't review teacherRequest")
            raise InternalServerException("can't review teacherRequest") from e

        def delete_request(self, db: Session, req_id: int):
            try:
                req = self.repo.get(db, id=req_id)

                if req is None:
                    raise NotFoundException(
                        f"there isn't any request with this id {req_id}"
                    )

                if req.status != RequestStatus.pending:
                    raise BadRequestException("can't delete a reviewed request")

                self.repo.remove(db, id=req_id)

                logger.info(f"request deleted with id {req_id}")

                return {"message": "request deleted successfully"}

            except HTTPException:
                raise
            except Exception:
                logger.exception("can't delete teacherRequest")
                raise InternalServerException("can't delete teacherRequest")
