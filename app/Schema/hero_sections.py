from typing import Optional
from fastapi import Form, File, UploadFile
from pydantic import BaseModel, ConfigDict


class HeroCreate(BaseModel):
    title: str
    subtitle: Optional[str] = None
    description: Optional[str] = None

    image: UploadFile

    primary_button_text: Optional[str] = None
    primary_button_link: Optional[str] = None

    secondary_button_text: Optional[str] = None
    secondary_button_link: Optional[str] = None

    is_active: bool = True

    @classmethod
    def as_form(
        cls,
        title: str = Form(...),
        subtitle: Optional[str] = Form(None),
        description: Optional[str] = Form(None),

        image: UploadFile = File(...),

        primary_button_text: Optional[str] = Form(None),
        primary_button_link: Optional[str] = Form(None),

        secondary_button_text: Optional[str] = Form(None),
        secondary_button_link: Optional[str] = Form(None),

        is_active: bool = Form(True),
    ):
        return cls(
            title=title,
            subtitle=subtitle,
            description=description,
            image=image,
            primary_button_text=primary_button_text,
            primary_button_link=primary_button_link,
            secondary_button_text=secondary_button_text,
            secondary_button_link=secondary_button_link,
            is_active=is_active,
        )


class HeroUpdate(BaseModel):
    title: Optional[str] = None
    subtitle: Optional[str] = None
    description: Optional[str] = None

    image: Optional[UploadFile] = None

    primary_button_text: Optional[str] = None
    primary_button_link: Optional[str] = None

    secondary_button_text: Optional[str] = None
    secondary_button_link: Optional[str] = None

    is_active: Optional[bool] = None

    @classmethod
    def as_form(
        cls,
        title: Optional[str] = Form(None),
        subtitle: Optional[str] = Form(None),
        description: Optional[str] = Form(None),

        image: Optional[UploadFile] = File(None),

        primary_button_text: Optional[str] = Form(None),
        primary_button_link: Optional[str] = Form(None),

        secondary_button_text: Optional[str] = Form(None),
        secondary_button_link: Optional[str] = Form(None),

        is_active: Optional[bool] = Form(None),
    ):
        return cls(
            title=title,
            subtitle=subtitle,
            description=description,
            image=image,
            primary_button_text=primary_button_text,
            primary_button_link=primary_button_link,
            secondary_button_text=secondary_button_text,
            secondary_button_link=secondary_button_link,
            is_active=is_active,
        )


class HeroResponse(BaseModel):
    id: int

    title: str
    subtitle: Optional[str]
    description: Optional[str]

    image: str

    primary_button_text: Optional[str]
    primary_button_link: Optional[str]

    secondary_button_text: Optional[str]
    secondary_button_link: Optional[str]

    is_active: bool

    model_config = ConfigDict(from_attributes=True)