from app.repositories.base import CRUDBase
from app.models.course import Course
from fastapi import HTTPException
from app.Schema.course import CourseCreate, CourseUpdate
from app.service.storage.local_storage import LocalStorage
from app.exceptions import InternalServerException, NotFoundException
from app.repositories.course_repository import CourseRepository
from app.Schema.course_filter import CourseFilter, CourseListResponse
from app.Schema.common.pagination import PaginatedResponse
from math import ceil
from app.models.course_access import CourseAccess
from app.Schema.access import CourseAccessCreate, CourseAccessUpdate
from app.service.teacher_service import teacherService


class CourseService:
    def __init__(
        self,
        teacher_service: teacherService,
        repo: CourseRepository,
        access_repo: CRUDBase[CourseAccess, CourseAccessCreate, CourseAccessUpdate],
    ):
        self.repo = repo
        self.access_repo = access_repo
        self.teacher_service = teacher_service

    def create_course(self, db, data: CourseCreate, banner, trailer):
        banner_url = None
        trailer_url = None
        storage = LocalStorage()
        if banner:

            banner_url = storage.save(banner, "uploads")
            print(banner_url)

        if trailer:
            trailer_url = storage.save(trailer, "uploads")
        data.banner = banner_url
        data.trailer_url = trailer_url
        return self.repo.create(db, data)

    def have_access(self, db, course_id: int, user_id: int):
        try:
            access = self.access_repo.filter_by(
                db, course_id=course_id, user_id=user_id
            )
            return len(access) > 0
        except Exception as e:
            print(e)
            raise InternalServerException("failed to check access")

    def get_courses(self, db, filter_params: CourseFilter):
        try:
            rows, total_items = self.repo.get_courses(db, filter_params)

            result = []

            for course, firstname, lastname, rating, students, discount in rows:
                result.append(
                    CourseListResponse(
                        id=course.id,
                        course_hour=course.course_hour,
                        course_level=course.course_level,
                        slug=course.slug,
                        title=course.title,
                        banner=course.banner,
                        teacher_name=f"{firstname} {lastname}",
                        rating=float(rating) if rating is not None else 0.0,
                        students=students or 0,
                        price=course.price,
                        discount=discount,
                    )
                )

            total_pages = ceil(total_items / filter_params.page_size)

            return PaginatedResponse[CourseListResponse](
                items=result,
                page=filter_params.page,
                page_size=filter_params.page_size,
                total_items=total_items,
                total_pages=total_pages,
                has_next=filter_params.page < total_pages,
                has_previous=filter_params.page > 1,
            )

        except Exception as e:
            import traceback

            traceback.print_exc()
            raise e

    def get_my_course(self, db, user_id: int):
        try:
            print(user_id)
            return self.repo.get_my_course(db, user_id)
        except Exception as e:
            print(e)
            raise InternalServerException("cant get my courses")

    def get_course(self, db, course_id: int):
        try:
            result, reviews, section, summary, teacher_detail = (
                self.repo.get_courses_byId(db, course_id)
            )

            if result is None:
                raise NotFoundException("course")

            course, firstname, lastname, rating, students, discount = result

            return {
                "course": course,
                "review": reviews,
                "teacher_firstname": firstname,
                "teacher_lastname": lastname,
                "rating": float(rating or 0),
                "students": students,
                "discount": discount,
                "section": section,
                "summary": summary,
                "teacher_detail": teacher_detail,
            }

        except HTTPException:
            raise
        except Exception as e:
            print(e)
            raise InternalServerException("cant get course ")

    def update_course(self, db, course_id: int, data: CourseUpdate, banner, trailer):

        storage = LocalStorage()

        db_course = self.repo.get(db, course_id)

        if not db_course:
            raise NotFoundException("course")

        update_data = data.model_dump(exclude_unset=True)

        if banner:
            if db_course.banner:
                storage.delete(db_course.banner)

            update_data["banner"] = storage.save(banner, "uploads")

        if trailer:
            if db_course.trailer_url:
                storage.delete(db_course.trailer_url)

            update_data["trailer_url"] = storage.save(trailer, "uploads")

        return self.repo.update(db, db_course, update_data)
    def get_by_teacher_id(self, db, user_id: int):
        teacher = self.teacher_service.get_teacher_by_user_id(db, user_id)
        return self.repo.filter_by(db, teacher_id=teacher.id)

    def get_course_by_category_id(self, db, category_id):
        return self.repo.filter_by(db, category_id=category_id)

    def delete_course(self, db, course_id: int):
        storage = LocalStorage()
        course = self.get_course(db, course_id)
        if course.banner:
            if not storage.delete(course.banner):
                return None
        if course.trailer_url:
            if not storage.delete(course.trailer_url):
                return None
        return self.repo.delete(db, course_id)
