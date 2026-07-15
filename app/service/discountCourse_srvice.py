from sqlalchemy.orm import Session
from app.models.discount_course import DiscountCourse
from app.repositories.base import CRUDBase
from app.Schema.discount_course import DiscountCourseCreate , DiscountCourseUpdate
from app.exceptions import InternalServerException


class DiscountCourseService:

    def __init__(self, repo : CRUDBase[DiscountCourse , DiscountCourseCreate , DiscountCourseUpdate ]):
        self.repo = repo


    def create_discount_course(
        self,
        db: Session,
        data: DiscountCourseCreate
    ):

        try:

            return self.repo.create(
                db,
                data
            )

        except Exception as e:
            print(e)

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

        except Exception as e:
            print(e)

            raise InternalServerException(
                "cant get discount courses"
            )


    def delete_discount_course(
        self,
        db: Session,
        discount_course_id: int
    ):

        try:

            return self.repo.delete(
                db,
                discount_course_id
            )

        except Exception as e:
            print(e)

            raise InternalServerException(
                "cant delete discount course"
            )