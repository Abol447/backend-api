from datetime import datetime
from typing import Optional

from fastapi import Form
from pydantic import BaseModel, ConfigDict, Field, computed_field


class LessonCreate(BaseModel):
    section_id: int
    title: str
    content: Optional[str] = None
    is_free: bool = False
    order_index: int | None = None
    duration: int = 0

    # فقط سرور پر می‌کنه (توی as_form نیست)
    video_id: Optional[str] = None
    video_status: str = "none"

    @classmethod
    def as_form(
        cls,
        section_id: int = Form(...),
        title: str = Form(...),
        content: Optional[str] = Form(None),
        is_free: bool = Form(False),
        order_index: int | None = Form(None),
        duration: int = Form(0),
    ):
        return cls(
            section_id=section_id,
            title=title,
            content=content,
            is_free=is_free,
            order_index=order_index,
            duration=duration,
        )


class LessonResponseSection(BaseModel):
    id: int
    title: str
    duration: int
    order_index: int
    is_free: bool

    model_config = ConfigDict(from_attributes=True)


class LessonUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_free: Optional[bool] = None
    order_index: Optional[int] = None
    duration: Optional[int] = None

    @classmethod
    def as_form(
        cls,
        title: Optional[str] = Form(None),
        content: Optional[str] = Form(None),
        is_free: Optional[bool] = Form(None),
        order_index: Optional[int] = Form(None),
        duration: Optional[int] = Form(None),
    ):
        return cls(
            title=title,
            content=content,
            is_free=is_free,
            order_index=order_index,
            duration=duration,
        )


class LessonOrderUpdate(BaseModel):
    id: int = Field(gt=0)
    order_index: int = Field(ge=0)


class LessonResponse(BaseModel):
    id: int
    section_id: int
    title: str
    content: Optional[str]
    is_free: bool
    order_index: int
    duration: int

    video_status: str = "none"
    # از دیتابیس خونده می‌شه ولی توی خروجی JSON نمی‌ره
    video_id: Optional[str] = Field(default=None, exclude=True)

    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def playlist_url(self) -> Optional[str]:
        if self.video_id and self.video_status == "ready":
            return f"/api/videos/{self.video_id}/index.m3u8"
        return None

    model_config = ConfigDict(from_attributes=True)


class download(BaseModel):
    lesson_id: int
