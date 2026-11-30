from datetime import datetime

import pytest
from fastapi import BackgroundTasks, HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.Schema.lesson import LessonOrderUpdate
from app.core.database import Base
from app.models.TeacherProfile import TeacherProfile
from app.models.course import Course, CourseStatus
from app.models.lesson import Lesson
from app.models.role import Role
from app.models.section import CourseSection
from app.models.user import User
from app.repositories.base import CRUDBase
from app.repositories.course_repository import CourseRepository
from app.Schema.course import CourseUpdate
from app.Schema.lesson import LessonUpdate
from app.Schema.section import CourseSectionUpdate
from app.service.course_service import CourseService
from app.service.lesson_service import LessonService
from app.service.section_service import SectionService


@pytest.fixture
def lesson_db():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(
        engine,
        tables=[
            Role.__table__, User.__table__, TeacherProfile.__table__,
            Course.__table__, CourseSection.__table__, Lesson.__table__,
        ],
    )
    with Session(engine) as db:
        db.execute(User.__table__.insert().values(
            id=10, phone_number="09120000000", created_at=datetime(2026, 1, 1)
        ))
        db.execute(TeacherProfile.__table__.insert().values(id=4, user_id=10))
        db.execute(Course.__table__.insert().values(id=3, teacher_id=4, title="Course"))
        db.execute(CourseSection.__table__.insert(), [
            {"id": 5, "course_id": 3, "title": "First", "order_index": 0},
            {"id": 6, "course_id": 3, "title": "Second", "order_index": 1},
        ])
        db.execute(Lesson.__table__.insert(), [
            {"id": 1, "section_id": 5, "title": "One", "order_index": 0},
            {"id": 2, "section_id": 5, "title": "Two", "order_index": 1},
            {"id": 3, "section_id": 6, "title": "Other", "order_index": 0},
        ])
        db.commit()
        yield db


def test_teacher_reorders_lessons_within_section(lesson_db):
    service = LessonService(CRUDBase(Lesson), None)
    result = service.update_order(lesson_db, 5, [
        LessonOrderUpdate(id=2, order_index=0),
        LessonOrderUpdate(id=1, order_index=1),
    ], user_id=10)

    assert [lesson.id for lesson in result] == [2, 1]
    assert [lesson.id for lesson in service.filter_by_section_id(lesson_db, 5)] == [2, 1]
    assert lesson_db.scalar(select(Lesson.order_index).where(Lesson.id == 3)) == 0


def test_reorder_rejects_lessons_from_another_section(lesson_db):
    service = LessonService(CRUDBase(Lesson), None)

    with pytest.raises(HTTPException) as error:
        service.update_order(lesson_db, 5, [
            LessonOrderUpdate(id=1, order_index=1),
            LessonOrderUpdate(id=3, order_index=0),
        ], user_id=10)

    assert error.value.status_code == 400
    assert lesson_db.scalar(select(Lesson.order_index).where(Lesson.id == 1)) == 0


def test_reorder_rejects_non_owner(lesson_db):
    service = LessonService(CRUDBase(Lesson), None)

    with pytest.raises(HTTPException) as error:
        service.update_order(lesson_db, 5, [
            LessonOrderUpdate(id=2, order_index=0),
            LessonOrderUpdate(id=1, order_index=1),
        ], user_id=11)

    assert error.value.status_code == 403


def test_editing_published_course_section_lesson_or_order_returns_it_to_draft(lesson_db):
    db = lesson_db
    course = db.get(Course, 3)
    course_service = CourseService(None, CourseRepository(), None)
    section_service = SectionService(CRUDBase(CourseSection))
    lesson_service = LessonService(CRUDBase(Lesson), section_service)

    course.status = CourseStatus.published
    db.commit()
    course_service.update_course(db, 3, CourseUpdate(title="Updated"), None, None)
    assert course.status == CourseStatus.draft

    course.status = CourseStatus.published
    db.commit()
    section_service.update_section(db, 5, CourseSectionUpdate(title="Updated"))
    assert course.status == CourseStatus.draft

    course.status = CourseStatus.published
    db.commit()
    lesson_service.update_lesson(db, 1, LessonUpdate(title="Updated"), None, BackgroundTasks())
    assert course.status == CourseStatus.draft

    course.status = CourseStatus.published
    db.commit()
    lesson_service.update_order(db, 5, [
        LessonOrderUpdate(id=2, order_index=0),
        LessonOrderUpdate(id=1, order_index=1),
    ], user_id=10)
    assert course.status == CourseStatus.draft


def test_empty_update_keeps_published_course_published(lesson_db):
    db = lesson_db
    course = db.get(Course, 3)
    course.status = CourseStatus.published
    db.commit()

    CourseService(None, CourseRepository(), None).update_course(
        db, 3, CourseUpdate(title=None), None, None
    )
    assert course.status == CourseStatus.published
