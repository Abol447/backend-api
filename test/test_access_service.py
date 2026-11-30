from datetime import datetime

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.Schema.access import CourseAccessCreate, CourseAccessUpdate, FreeAccessResponse
from app.core.database import Base
from app.models.TeacherProfile import TeacherProfile
from app.models.course import Course, CourseStatus
from app.models.course_access import AccessType, CourseAccess
from app.models.role import Role
from app.models.user import User
from app.repositories.access_repository import AccessRepository
from app.repositories.course_repository import CourseRepository
from app.service.accsess_service import AccessService
from app.service.course_service import CourseService


def test_access_service_create_update_list_and_delete():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(
        engine,
        tables=[Role.__table__, User.__table__, TeacherProfile.__table__, Course.__table__, CourseAccess.__table__],
    )
    with Session(engine) as db:
        db.execute(User.__table__.insert().values(
            id=10, phone_number="09120000000", created_at=datetime(2026, 1, 1)
        ))
        db.execute(TeacherProfile.__table__.insert().values(id=4, user_id=10))
        db.execute(Course.__table__.insert().values(id=3, teacher_id=4, title="Course"))
        db.commit()

        service = AccessService(AccessRepository())
        assert service.get_accesses(db) == []
        access = service.create_access(db, CourseAccessCreate(
            user_id=10, course_id=3, access_type="manual"
        ))
        assert access.access_type == AccessType.ADMIN
        assert service.have_access(db, user_id=10, course_id=3)
        assert service.get_access(db, access.id).id == access.id

        updated = service.update_access(
            db, access.id, CourseAccessUpdate(access_type=AccessType.GIFT)
        )
        assert updated.access_type == AccessType.GIFT
        assert len(service.get_accesses(db)) == 1

        deleted = service.delete_access(db, access.id)
        assert deleted.id == access.id
        assert not service.have_access(db, user_id=10, course_id=3)
        with pytest.raises(HTTPException) as error:
            service.get_access(db, access.id)
        assert error.value.status_code == 404


def test_free_access_requires_published_free_course_and_is_idempotent():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(
        engine,
        tables=[Role.__table__, User.__table__, TeacherProfile.__table__, Course.__table__, CourseAccess.__table__],
    )
    with Session(engine) as db:
        db.add_all([User(id=10, phone_number="09120000000"), User(id=11, phone_number="09120000001")])
        db.flush()
        db.add(TeacherProfile(id=4, user_id=10))
        db.flush()
        db.add_all([
            Course(id=1, teacher_id=4, title="Free", is_free=True, status=CourseStatus.published),
            Course(id=2, teacher_id=4, title="Paid", is_free=False, status=CourseStatus.published),
            Course(id=3, teacher_id=4, title="Draft", is_free=True, status=CourseStatus.draft),
        ])
        db.commit()

        repo = AccessRepository()
        course_service = CourseService(None, CourseRepository(), repo)
        service = AccessService(repo, course_service)

        access = service.get_free_access(db, user_id=11, course_id=1)
        assert access.access_type == AccessType.FREE
        assert FreeAccessResponse.model_validate(access).access_type == AccessType.FREE
        assert service.get_free_access(db, user_id=11, course_id=1).id == access.id
        assert len(repo.filter_by(db, user_id=11, course_id=1)) == 1

        for course_id, expected_status in [(2, 400), (3, 400), (999, 404)]:
            with pytest.raises(HTTPException) as error:
                service.get_free_access(db, user_id=11, course_id=course_id)
            assert error.value.status_code == expected_status
        assert not repo.filter_by(db, user_id=11, course_id=2)

    engine.dispose()
