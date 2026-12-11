from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.notification import NotificationEventType


class NotificationCreate(BaseModel):
    req_id: int
    recipient_user_id: int | None = None
    event_type: NotificationEventType


class NotificationOut(NotificationCreate):
    id: int
    read_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationUpdate(BaseModel):
    recipient_user_id: int | None = None
    event_type: NotificationEventType | None = None
    read_at: datetime | None
