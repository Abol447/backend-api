from fastapi import HTTPException
from app.Schema.access import CourseAccessCreate, CourseAccessUpdate
from app.models.course_access import CourseAccess
from app.service.course_service import CourseService
from app.Schema.review import CourseReviewCreate, CourseReviewUpdate
from app.models.review import CourseReview
from app.repositories.base import CRUDBase
from app.exceptions import (
    NotFoundException,
    InternalServerException,
    ForbiddenException
)
import logging
# [Cline] Added: logging import.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


class CourseReviewService:
    def __init__(
        self,
        repo: CRUDBase[CourseReview, CourseReviewCreate, CourseReviewUpdate] ,
        
    ):
        self.repo = repo
      

    def create_review(self, db, data: CourseReviewCreate , user_id :int , course_service :CourseService)  :
        try:
            if  course_service.have_access(db , user_id , data.course_id):
                if len(self.repo.filter_by(db ,  user_id = user_id , course_id = data.course_id)) > 0 :
                    raise ForbiddenException("you have already commit a riview for this course")
                data.user_id = user_id
                return self.repo.create(db, data) 
            raise ForbiddenException("you dont have access to this course ")
        except HTTPException:
            raise

        except Exception as e:
            db.rollback()
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to create review")
            raise InternalServerException(
                message="Failed to create review"
            )

    def get_reviews(self, db):
        try:
            return self.repo.get_all(db)

        except HTTPException:
            raise

        except Exception:
            # [Cline] Added: logger.exception call (was a bare except with no logging).
            logger.exception("failed to get reviews")
            raise InternalServerException(
                message="Failed to get reviews"
            )

    def get_review(self, db, review_id: int):
        try:
            review = self.repo.get(db, review_id)

            if not review:
                raise NotFoundException("Review")

            return review

        except HTTPException:
            raise

        except Exception:
            # [Cline] Added: logger.exception call (was a bare except with no logging).
            logger.exception("failed to get review id=%s", review_id)
            raise InternalServerException(
                message="Failed to get review"
            )

    def update_review(self, db, review_id: int, data: CourseReviewUpdate):
        try:
            db_review = self.get_review(db, review_id)

            update_data = data.model_dump(exclude_unset=True)

            return self.repo.update(db, db_review, update_data)

        except HTTPException:
            raise

        except Exception:
            db.rollback()
            # [Cline] Added: logger.exception call (was a bare except with no logging).
            logger.exception("failed to update review id=%s", review_id)
            raise InternalServerException(
                message="Failed to update review"
            )

    def delete_review(self, db, review_id: int):
        try:
            db_review = self.get_review(db, review_id)

            return self.repo.delete(db, db_review)

        except HTTPException:
            raise

        except Exception:
            db.rollback()
            # [Cline] Added: logger.exception call (was a bare except with no logging).
            logger.exception("failed to delete review id=%s", review_id)
            raise InternalServerException(
                message="Failed to delete review"
            )

    def filter_reviews_by_course_id(self, db, course_id: int):
        try:
            return self.repo.filter_by(db, course_id=course_id)

        except HTTPException:
            raise

        except Exception:
            # [Cline] Added: logger.exception call (was a bare except with no logging).
            logger.exception("failed to get course reviews for course id=%s", course_id)
            raise InternalServerException(
                message="Failed to get course reviews"
            )