from typing import Optional

from fastapi import Form
from pydantic import BaseModel, ConfigDict


class categoryCreate(BaseModel):
    title: str
    slug: str
    parent_id: Optional[int] = None

    @classmethod
    def as_form(
        cls,
        title: str = Form(...),
        slug: str = Form(...),
        parent_id: Optional[int] = Form(None),
    ):
        return cls(title=title, slug=slug, parent_id=parent_id)


class categoryUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    parent_id: Optional[int] = None

    @classmethod
    def as_form(
        cls,
        title: Optional[str] = Form(None),
        slug: Optional[str] = Form(None),
        parent_id: Optional[int] = Form(None),
        clear_parent: bool = Form(False),  # true = دسته‌بندی بره به ریشه (بدون والد)
    ):
        # فقط فیلدهایی که واقعاً فرستاده شدن؛ وگرنه None مقدار قبلی رو پاک می‌کنه
        data = {}
        if title:
            data["title"] = title
        if slug:
            data["slug"] = slug
        if clear_parent:
            data["parent_id"] = None
        elif parent_id is not None:
            data["parent_id"] = parent_id
        return cls(**data)


class categoryResponse(BaseModel):
    id: int
    title: str
    slug: str
    icon: Optional[str] = None
    parent_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
