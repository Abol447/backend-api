from sqlalchemy import func
from sqlalchemy.orm import Session

from app.repositories.base import CRUDBase
from app.models.course_access import CourseAccess
from app.Schema.access import CourseAccessCreate, CourseAccessUpdate
from app.models.TeacherProfile import TeacherProfile
from app.models.course import Course
from app.models.user import User
from app.models.StudentProfile import StudentProfile


class AccessRepository(CRUDBase[CourseAccess, CourseAccessCreate, CourseAccessUpdate]):

    def __init__(self):
        super().__init__(CourseAccess)

    def get_teacher_student(
        self, db: Session, teacher_id: int, course_id: int | None = None
    ):
        first_access_per_student = (
            db.query(func.min(CourseAccess.id).label("id"))
            .group_by(CourseAccess.course_id, CourseAccess.user_id)
            .subquery()
        )
        query = (
            db.query(
                CourseAccess.id.label("id"),
                CourseAccess.user_id.label("user_id"),
                CourseAccess.course_id.label("course_id"),
                Course.title.label("course_title"),
                StudentProfile.name.label("name"),
                StudentProfile.last_name.label("last_name"),
                StudentProfile.birthday.label("birthday"),
                CourseAccess.created_at.label("created_at"),
            )
            .join(first_access_per_student, CourseAccess.id == first_access_per_student.c.id)
            .join(Course, CourseAccess.course_id == Course.id)
            .join(TeacherProfile, TeacherProfile.id == Course.teacher_id)
            .join(User, User.id == CourseAccess.user_id)
            .outerjoin(StudentProfile, StudentProfile.user_id == User.id)
            .filter(TeacherProfile.id == teacher_id)
            .order_by(CourseAccess.created_at.desc(), CourseAccess.id.desc())
        )
        if course_id is not None:
            query = query.filter(Course.id == course_id)
        return query.all()
