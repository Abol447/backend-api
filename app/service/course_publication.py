from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import NotFoundException
from app.models.course import Course, CourseStatus


def mark_published_course_draft(db: Session, course_id: int) -> None:
    course = db.scalar(
        select(Course).where(Course.id == course_id).with_for_update()
    )
    if course is None:
        raise NotFoundException("course")
    if course.status == CourseStatus.published:
        course.status = CourseStatus.draft
