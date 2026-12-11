from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.Schema.notification import NotificationCreate
from app.models.notification import NotificationEventType
from app.routers.notification_router import create_notification, router


def test_notification_route_leaves_commit_to_caller():
    db = Mock()
    service = Mock()
    notification = Mock()
    service.create_req.return_value = notification
    data = NotificationCreate(
        req_id=12,
        event_type=NotificationEventType.REQUEST_CREATED,
    )

    assert create_notification(data, db, service, {"role": "admin"}) is notification
    service.create_req.assert_called_once_with(db, data)
    db.commit.assert_not_called()
    db.refresh.assert_called_once_with(notification)


def test_notification_route_rolls_back_on_create_error():
    db = Mock()
    service = Mock()
    service.create_req.side_effect = RuntimeError("create failed")
    data = NotificationCreate(
        req_id=12,
        event_type=NotificationEventType.REQUEST_CREATED,
    )

    with pytest.raises(RuntimeError):
        create_notification(data, db, service, {"role": "admin"})
    db.rollback.assert_called_once()
    db.commit.assert_not_called()


def test_notification_route_does_not_commit_empty_service_result():
    db = Mock()
    service = Mock()
    service.create_req.return_value = None
    data = NotificationCreate(
        req_id=12,
        event_type=NotificationEventType.REQUEST_CREATED,
    )

    with pytest.raises(HTTPException) as error:
        create_notification(data, db, service, {"role": "admin"})
    assert error.value.status_code == 500
    db.rollback.assert_called_once()
    db.commit.assert_not_called()


def test_notification_route_requires_admin():
    route = next(route for route in router.routes if route.path == "/notifications/")
    role_dependency = next(
        dependency.call for dependency in route.dependant.dependencies
        if dependency.name == "_"
    )
    assert role_dependency.__closure__[0].cell_contents == ("admin",)
