import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.Schema.access import CourseAccessCreate, CourseAccessUpdate
from app.exceptions import BadRequestException, InternalServerException, NotFoundException
from app.models.TeacherProfile import TeacherProfile
from app.models.course import Course, CourseStatus
from app.models.course_access import CourseAccess
from app.repositories.access_repository import AccessRepository
from app.service.course_service import CourseService

logger = logging.getLogger(__name__)


class AccessService:
    def __init__(self, repo: AccessRepository, course_service: CourseService | None = None):
        self.repo = repo
        self.course_service = course_service

    def get_free_access(self, db: Session, user_id: int, course_id: int) -> CourseAccess:
        try:
            course = self.course_service.get_course_record(db, course_id)
            if course.status != CourseStatus.published:
                raise BadRequestException(message="دوره هنوز منتشر نشده است")
            if not course.is_free:
                raise BadRequestException(message="این دوره رایگان نیست")

            return self.repo.get_or_create_free_access(db, user_id, course_id)
        except HTTPException:
            db.rollback()
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to grant free access user_id=%s course_id=%s", user_id, course_id)
            raise InternalServerException(message="failed to grant free access")

    def create_access(
        self, db: Session, access_data: CourseAccessCreate
    ) -> CourseAccess:
        try:
            return self.repo.create(db, access_data)
        except HTTPException:
            db.rollback()
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to create access")
            raise InternalServerException(message="failed to create access")

    def get_access(self, db: Session, access_id: int) -> CourseAccess:
        try:
            access = self.repo.get(db, access_id)
            if access is None:
                raise NotFoundException(entity="access")
            return access
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get access id=%s", access_id)
            raise InternalServerException(message="failed to get access")

    def get_accesses(self, db: Session) -> list[CourseAccess]:
        try:
            return self.repo.get_all(db)
        except Exception:
            logger.exception("failed to get accesses")
            raise InternalServerException(message="failed to get accesses")

    def update_access(
        self, db: Session, access_id: int, access_data: CourseAccessUpdate
    ) -> CourseAccess:
        try:
            access = self.get_access(db, access_id)
            return self.repo.update(db, access, access_data)
        except HTTPException:
            db.rollback()
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to update access id=%s", access_id)
            raise InternalServerException(message="failed to update access")

    def delete_access(self, db: Session, access_id: int) -> CourseAccess:
        try:
            access = self.get_access(db, access_id)
            return self.repo.delete(db, access.id)
        except HTTPException:
            db.rollback()
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete access id=%s", access_id)
            raise InternalServerException(message="failed to delete access")

    def have_access(self, db: Session, user_id: int, course_id: int) -> bool:
        try:
            return bool(self.repo.filter_by(db, user_id=user_id, course_id=course_id))
        except Exception:
            logger.exception(
                "failed to check access user_id=%s course_id=%s", user_id, course_id
            )
            raise InternalServerException(message="failed to check access")

    def get_teacher_students(
        self, db: Session, teacher_user_id: int, course_id: int | None = None
    ):
        try:
            teacher = (
                db.query(TeacherProfile)
                .filter(TeacherProfile.user_id == teacher_user_id)
                .first()
            )
            if teacher is None:
                raise NotFoundException(entity="teacher")

            if course_id is not None:
                owned_course = (
                    db.query(Course.id)
                    .filter(Course.id == course_id, Course.teacher_id == teacher.id)
                    .first()
                )
                if owned_course is None:
                    raise NotFoundException(entity="course")

            return self.repo.get_teacher_student(db, teacher.id, course_id)
        except HTTPException:
            raise
        except Exception:
            logger.exception(
                "failed to get students teacher_user_id=%s course_id=%s",
                teacher_user_id,
                course_id,
            )
            raise InternalServerException(message="failed to get teacher students")
