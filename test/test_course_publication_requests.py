from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.Schema.request import (
    CoursePublicationRequestResponse,
    TeacherRequestCreate,
    TeacherRequestReview,
)
from app.core.database import Base
from app.models.TeacherProfile import TeacherProfile
from app.models.TeacherRequest import RequestStatus, RequestType, TeacherRequest
from app.models.course import Course, CourseStatus
from app.models.notification import Notification, NotificationEventType
from app.models.role import Role
from app.models.user import User
from app.repositories.base import CRUDBase
from app.service.teacher_request_service import TeacherRequestService
from app.service.notification_service import NotificationService


def test_publication_request_requires_approval_and_keeps_review_history():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(
        engine,
        tables=[
            Role.__table__, User.__table__, TeacherProfile.__table__,
            Course.__table__, TeacherRequest.__table__, Notification.__table__,
        ],
    )

    with Session(engine) as db:
        db.add_all([
            User(id=1, phone_number="09120000001"),
            User(id=2, phone_number="09120000002"),
            User(id=3, phone_number="09120000003"),
        ])
        db.flush()
        teacher = TeacherProfile(id=1, user_id=1, is_verified=False)
        other_teacher = TeacherProfile(id=2, user_id=2, is_verified=True)
        db.add_all([teacher, other_teacher])
        db.flush()
        db.add_all([
            Course(id=10, teacher_id=1, title="Draft", status=CourseStatus.draft),
            Course(id=11, teacher_id=2, title="Other", status=CourseStatus.draft),
        ])
        db.commit()

        teacher_service = Mock()
        teacher_service.get_teacher.side_effect = lambda session, user_id: session.query(
            TeacherProfile
        ).filter(TeacherProfile.user_id == user_id).first()
        notification_service = NotificationService(CRUDBase(Notification))
        service = TeacherRequestService(
            CRUDBase(TeacherRequest), teacher_service, notification_service
        )
        request_data = TeacherRequestCreate(
            course_id=10, request_type=RequestType.PUBLISH_COURSE
        )

        with pytest.raises(HTTPException) as error:
            service.create_req(db, request_data, user_id=1)
        assert error.value.status_code == 403

        teacher.is_verified = True
        db.commit()

        with pytest.raises(HTTPException) as error:
            service.create_req(
                db,
                TeacherRequestCreate(course_id=11, request_type=RequestType.PUBLISH_COURSE),
                user_id=1,
            )
        assert error.value.status_code == 404

        service.notif = Mock()
        service.notif.create_req.side_effect = HTTPException(
            status_code=500, detail="notification failed"
        )
        with pytest.raises(HTTPException) as error:
            service.create_req(db, request_data, user_id=1)
        assert error.value.detail == "notification failed"
        assert db.query(TeacherRequest).count() == 0
        assert db.query(Notification).count() == 0
        service.notif = notification_service

        first = service.create_req(db, request_data, user_id=1)
        first_notification = db.query(Notification).filter_by(req_id=first.id).one()
        assert first_notification.recipient_user_id is None
        assert first_notification.event_type == NotificationEventType.REQUEST_CREATED
        assert db.get(Course, 10).status == CourseStatus.draft
        assert len(service.get_publish_requests(db, RequestStatus.PENDING)) == 1
        assert CoursePublicationRequestResponse.model_validate(
            service.get_publish_requests(db)[0]
        ).course.title == "Draft"

        with pytest.raises(HTTPException) as error:
            service.create_req(db, request_data, user_id=1)
        assert error.value.status_code == 400

        rejected = service.review_request(
            db,
            TeacherRequestReview(id=first.id, status=RequestStatus.REJECTED, admin_message="Needs changes"),
            user_id=3,
        )
        assert rejected.status == RequestStatus.REJECTED
        assert db.get(Course, 10).status == CourseStatus.draft

        second = service.create_req(db, request_data, user_id=1)
        assert db.query(Notification).filter_by(req_id=second.id).count() == 1
        approved = service.approve_course_publication(db, course_id=10, admin_id=3)
        assert approved.id == second.id
        assert approved.reviewed_by == 3
        assert db.get(Course, 10).status == CourseStatus.published
        assert len(service.get_publish_requests(db)) == 2

        with pytest.raises(HTTPException) as error:
            service.approve_course_publication(db, course_id=10, admin_id=3)
        assert error.value.status_code == 404

        with pytest.raises(HTTPException) as error:
            service.create_req(db, request_data, user_id=1)
        assert error.value.status_code == 400

    engine.dispose()


def test_admin_publish_route_reviews_request(api):
    from app.routers.admin.course_router import publish, router

    route = next(route for route in router.routes if route.path == "/admin/course/published")
    role_dependency = next(
        dependency.call for dependency in route.dependant.dependencies
        if dependency.name == "user"
    )
    assert role_dependency.__closure__[0].cell_contents == ("admin",)

    service = Mock()
    publish(
        course_id=10,
        db=Mock(),
        user={"sub": "3", "role": "admin"},
        service=service,
    )
    service.approve_course_publication.assert_called_once()
    assert service.approve_course_publication.call_args.kwargs == {
        "course_id": 10,
        "admin_id": 3,
    }
