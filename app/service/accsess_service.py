from app.repositories.access_repository import AccessRepository
from app.models.TeacherProfile import TeacherProfile
from app.models.course import Course
from app.Schema.access import CourseAccessCreate, CourseAccessUpdate
from sqlalchemy.orm import Session
from app.exceptions import InternalServerException, NotFoundException
from fastapi import HTTPException
import logging

logger = logging.getLogger(__name__)


class AccessService:
    def __init__(self, repo: AccessRepository):
        self.repo = repo

    def create_access(self, db: Session, access_data: CourseAccessCreate):
        try:
            return self.repo.create(db, access_data)
        except Exception as e:

            db.rollback()
            logger.exception("failed to create access")
            raise InternalServerException(message="failed to create access")

    def get_access(self, db: Session, access_id: int):
        try:
            access = self.repo.get(db, access_id)
            if not access:
                raise NotFoundException(message="access not found")
            return access
        except HTTPException:
            raise

        except Exception as e:

            logger.exception("failed to get access id=%s", access_id)
            raise InternalServerException(message="failed to get access")

    def get_accesses(self, db: Session):
        try:
            accesses = self.repo.get_all(db)
            if not accesses:
                raise NotFoundException(message="accesses not found")
            return accesses
        except HTTPException:
            raise

        except Exception as e:

            logger.exception("failed to get accesses")
            raise InternalServerException(message="failed to get accesses")

    def update_access(
        self, db: Session, access_id: int, access_data: CourseAccessUpdate
    ):
        try:
            access = self.get_access(db, access_id)
            return self.repo.update(db, access, access_data)
        except HTTPException:
            raise

        except Exception as e:

            db.rollback()
            logger.exception("failed to update access id=%s", access_id)
            raise InternalServerException(message="failed to update access")

    def delete_access(self, db: Session, access_id: int):
        try:
            access = self.get_access(db, access_id)
            return self.repo.delete(db, access)
        except HTTPException:
            raise

        except Exception as e:

            db.rollback()
            logger.exception("failed to delete access id=%s", access_id)
            raise InternalServerException(message="failed to delete access")

    def have_access(self, db: Session, user_id: int, course_id: int) -> bool:
        try:
            accesses = self.repo.filter_by(db, user_id=user_id, course_id=course_id)

            return bool(accesses)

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
                raise NotFoundException("Teacher")

            if course_id is not None:
                owned_course = (
                    db.query(Course.id)
                    .filter(Course.id == course_id, Course.teacher_id == teacher.id)
                    .first()
                )
                if owned_course is None:
                    raise NotFoundException("Course")

            return self.repo.get_teacher_student(db, teacher.id, course_id)
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("failed to list students for teacher user id=%s", teacher_user_id)
            raise InternalServerException(message="failed to list teacher students") from exc
