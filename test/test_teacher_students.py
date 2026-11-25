from datetime import datetime

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

def test_teacher_students_are_scoped_to_owned_courses_and_unique(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    from app.core.database import Base
    from app.models.StudentProfile import StudentProfile
    from app.models.TeacherProfile import TeacherProfile
    from app.models.course import Course
    from app.models.course_access import CourseAccess
    from app.models.user import User
    from app.repositories.access_repository import AccessRepository
    from app.service.accsess_service import AccessService
    from app.Schema.access import TeacherStudentAccessResponse

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    type(Base.metadata).create_all(Base.metadata, engine)

    with Session(engine) as db:
        teacher_user = User(phone_number="09111111111")
        other_teacher_user = User(phone_number="09222222222")
        student_user = User(phone_number="09333333333")
        db.add_all([teacher_user, other_teacher_user, student_user])
        db.flush()

        teacher = TeacherProfile(user_id=teacher_user.id)
        other_teacher = TeacherProfile(user_id=other_teacher_user.id)
        profile = StudentProfile(
            user_id=student_user.id,
            name="Ali",
            last_name="Ahmadi",
            birthday=datetime(2000, 1, 1),
        )
        db.add_all([teacher, other_teacher, profile])
        db.flush()

        owned_course = Course(title="Owned", teacher_id=teacher.id, price=100)
        foreign_course = Course(title="Foreign", teacher_id=other_teacher.id, price=100)
        db.add_all([owned_course, foreign_course])
        db.flush()
        db.add_all(
            [
                CourseAccess(user_id=student_user.id, course_id=owned_course.id),
                CourseAccess(user_id=student_user.id, course_id=owned_course.id),
                CourseAccess(user_id=student_user.id, course_id=foreign_course.id),
            ]
        )
        db.commit()

        service = AccessService(AccessRepository())
        students = service.get_teacher_students(db, teacher_user.id)
        assert len(students) == 1
        assert students[0].course_id == owned_course.id
        assert students[0].name == "Ali"
        assert TeacherStudentAccessResponse.model_validate(students[0]).course_title == "Owned"

        assert len(service.get_teacher_students(db, teacher_user.id, owned_course.id)) == 1
        with pytest.raises(HTTPException) as error:
            service.get_teacher_students(db, teacher_user.id, foreign_course.id)
        assert error.value.status_code == 404

    engine.dispose()
