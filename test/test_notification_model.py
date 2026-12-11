from datetime import datetime

import pytest
from pydantic import ValidationError

from app.Schema.notification import NotificationCreate, NotificationOut
from app.models.notification import Notification, NotificationEventType


def test_notification_schema_supports_shared_admin_and_teacher_notifications():
    shared = NotificationCreate(
        req_id=12,
        event_type=NotificationEventType.REQUEST_CREATED,
    )
    assert shared.recipient_user_id is None

    teacher_notification = Notification(
        id=1,
        req_id=12,
        recipient_user_id=7,
        event_type=NotificationEventType.REQUEST_APPROVED,
        read_at=None,
        created_at=datetime(2026, 12, 3),
    )
    response = NotificationOut.model_validate(teacher_notification)
    assert response.recipient_user_id == 7
    assert response.event_type == NotificationEventType.REQUEST_APPROVED
    assert response.read_at is None

    with pytest.raises(ValidationError):
        NotificationCreate(req_id=12, event_type="unknown")


def test_notification_database_enum_matches_schema_values():
    assert Notification.__table__.c.event_type.type.enums == [
        event.value for event in NotificationEventType
    ]
