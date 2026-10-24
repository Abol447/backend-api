from sqlalchemy.orm import Session
from app.models.discount_course import DiscountCourse
from app.repositories.base import CRUDBase
from app.Schema.discount_course import DiscountCourseCreate , DiscountCourseUpdate
from app.exceptions import InternalServerException
import logging
# [Cline] Added: logging import.
from fastapi import HTTPException
# [Cline] Added: HTTPException import for re-raising known HTTP errors.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


class DiscountCourseService:

    def __init__(self, repo : CRUDBase[DiscountCourse , DiscountCourseCreate , DiscountCourseUpdate ]):
        self.repo = repo


    def create_discount_course(
        self,
        db: Session,
        data: DiscountCourseCreate
    ):

        try:

            result = self.repo.create(
                db,
                data
            )
            logger.info("discount course created id=%s", result.id)
            return result

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create discount course")
            raise InternalServerException(
                "cant create discount course"
            )


    def get_discount_courses(
        self,
        db: Session
    ):

        try:

            return self.repo.get_all(
                db
            )

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get discount courses")
            raise InternalServerException(
                "cant get discount courses"
            )


    def delete_discount_course(
        self,
        db: Session,
        discount_course_id: int
    ):

        try:

            result = self.repo.delete(
                db,
                discount_course_id
            )
            logger.info("discount course deleted id=%s", discount_course_id)
            return result

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to delete discount course")
            raise InternalServerException(
                "cant delete discount course"
            )