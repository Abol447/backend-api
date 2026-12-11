from app.repositories.base import CRUDBase
from app.models.course import Course
from fastapi import HTTPException
from app.Schema.course import CourseCreate, CourseUpdate, CoursePublished, CourseStatus
from app.service.storage.local_storage import LocalStorage
from app.exceptions import InternalServerException, NotFoundException
from app.repositories.course_repository import CourseRepository
from app.Schema.course_filter import CourseFilter, CourseListResponse
from app.Schema.common.pagination import PaginatedResponse
from math import ceil
from app.models.course_access import CourseAccess
from app.Schema.access import CourseAccessCreate, CourseAccessUpdate
from app.service.teacher_service import teacherService
from app.service.course_publication import mark_published_course_draft
from app.exceptions import InternalServerException, NotFoundException
import logging

logger = logging.getLogger(__name__)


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

    def create_course(self, db, data: CourseCreate, banner, trailer, user_id: int):
        try:
            teacher = self.teacher_service.repo.filter_by(db, user_id=user_id)
            if len(teacher) == 0:
                raise NotFoundException("teacher was not found")
            banner_url = None
            trailer_url = None
            storage = LocalStorage()
            if banner:

                banner_url = storage.save(banner, "uploads")
                logger.debug("course banner saved %s", banner_url)

            if trailer:
                trailer_url = storage.save(trailer, "uploads")
            data.banner = banner_url
            data.trailer_url = trailer_url
            data.teacher_id = teacher[0].id
            result = self.repo.create(db, data)
            logger.info("course created id=%s", result.id)
            return result
        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create course")
            raise InternalServerException(f"failed to create course e => {e}")

    def have_access(self, db, course_id: int, user_id: int):
        try:
            access = self.access_repo.filter_by(
                db, course_id=course_id, user_id=user_id
            )
            return len(access) > 0
        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to check access")
            raise InternalServerException("failed to check access")

    def get_course_record(self, db, course_id: int) -> Course:
        try:
            course = self.repo.get(db, course_id)
            if course is None:
                raise NotFoundException(entity="course")
            return course
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get course id=%s", course_id)
            raise InternalServerException(message="failed to get course")

    def get_courses(self, db, filter_params: CourseFilter):
        try:
            rows, total_items = self.repo.get_courses(db, filter_params)

            result = []

            for course, firstname, lastname, rating, review_count, students, discount in rows:
                result.append(
                    CourseListResponse(
                        id=course.id,
                        expire_time=course.expire_time,
                        course_hour=course.course_hour,
                        course_level=course.course_level,
                        slug=course.slug,
                        title=course.title,
                        banner=course.banner,
                        teacher_name=f"{firstname} {lastname}",
                        rating=float(rating) if rating is not None else 0.0,
                        review_count=review_count or 0,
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

        except HTTPException:

            raise
        except Exception as e:

            logger.exception("failed to get courses")
            raise InternalServerException("failed to get courses")

    def get_my_course(self, db, user_id: int):
        try:
            # [Cline] Changed: replaced print(user_id) with logger.debug.
            logger.debug("get_my_course user_id=%s", user_id)
            return self.repo.get_my_course(db, user_id)
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get my courses")
            raise InternalServerException("cant get my courses")

    def get_course(self, db, course_id: int):
        try:
            result, reviews, section, summary, teacher_detail, files = (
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
                "files": files,
                "students": students,
                "discount": discount,
                "section": section,
                "summary": summary,
                "teacher_detail": teacher_detail,
            }

        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get course id=%s", course_id)
            raise InternalServerException("cant get course ")

    def update_course(self, db, course_id: int, data: CourseUpdate, banner, trailer):
        try:
            storage = LocalStorage(allowed_ext={"mp4", "mov", "mkv", "jpg"})
            db_course = self.repo.get(db, course_id)

            if not db_course:
                raise NotFoundException("course")

            update_data = {
                key: value
                for key, value in data.model_dump(exclude_unset=True).items()
                if value is not None
            }

            if banner:
                if db_course.banner:
                    storage.delete(db_course.banner)

                update_data["banner"] = storage.save(banner, "uploads")

            if trailer:
                if db_course.trailer_url:
                    storage.delete(db_course.trailer_url)

                update_data["trailer_url"] = storage.save(trailer, "uploads")

            if update_data:
                mark_published_course_draft(db, course_id)
            return self.repo.update(db, db_course, update_data)

        except HTTPException:
            raise
        except Exception:
            logger.exception("Failed to update course id=%s", course_id)
            raise

    def get_by_teacher_id(self, db, user_id: int, status: CourseStatus | None = None):
        try:
            teacher = self.teacher_service.get_teacher_by_user_id(db, user_id)
            filters = {"teacher_id": teacher.id}
            if status is not None:
                filters["status"] = status
            return self.repo.filter_by(db, **filters)

        except HTTPException:
            raise
        except Exception:
            logger.exception("Failed to get courses for user_id=%s", user_id)
            raise

    def get_course_by_category_id(self, db, category_id):
        try:
            return self.repo.filter_by(db, category_id=category_id)

        except HTTPException:
            raise
        except Exception:
            logger.exception("Failed to get courses for category_id=%s", category_id)
            raise

    def delete_course(self, db, course_id: int):
        try:
            storage = LocalStorage()
            course = (self.get_course(db, course_id))["course"]

            if course.banner:
                if not storage.delete(course.banner):
                    return None

            if course.trailer_url:
                if not storage.delete(course.trailer_url):
                    return None

            return self.repo.delete(db, course_id)

        except HTTPException:
            raise
        except Exception:
            logger.exception("Failed to delete course id=%s", course_id)
            raise

    def publish_course(self, db, course_data: CoursePublished, user_id: int):
        try:
            db_course = self.repo.get(db=db, id=course_data.course_id)
            if db_course is None or db_course.teacher.user_id != user_id:
                raise HTTPException(status_code=404, detail="Course not found")
            if not db_course.teacher.is_verified:
                raise HTTPException(
                    status_code=403,
                    detail="برای انتشار دوره، ابتدا باید هویت مدرس تأیید شود. درخواست تأیید هویت خود را ثبت کنید.",
                )
            course = self.repo.update(db, db_course, {"status": CourseStatus.published})
            logger.info("course published successfuly")
            return course
        except HTTPException:
            raise
        except Exception:
            logger.exception("Can't publish course")
            raise InternalServerException("Can't publish course")

    def get_all_corses(self, db, admin_id: int):
        try:
            courses = self.repo.get_all(db)
            logger.info(f"get all courses for admin {admin_id}")
            return courses
        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"can't get all_courses")
            raise InternalServerException(f"cant get all courses {e}")
