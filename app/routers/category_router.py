from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import require_roles
from app.exceptions import NotFoundException
from app.models.category import Category
from app.repositories.base import CRUDBase
from app.Schema.category import categoryCreate, categoryResponse, categoryUpdate
from app.service.category_service import CategoryService

router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
)


def get_category_service():
    repo = CRUDBase[Category, categoryCreate, categoryUpdate](Category)
    return CategoryService(repo)


# ---------- عمومی (نمایش سایت) ----------
@router.get("/", response_model=list[categoryResponse])
def get_categories(
    db: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
):
    return category_service.get_categories(db)


@router.get("/parent/{parent_id}", response_model=list[categoryResponse])
def get_categories_by_parent_id(
    parent_id: int,
    db: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
):
    return category_service.get_category_by_parent_id(db, parent_id)


@router.get("/{category_id}", response_model=categoryResponse)
def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
):
    category = category_service.get_category(db, category_id)
    if not category:
        raise NotFoundException("Category")
    return category


# ---------- فقط ادمین (فرم multipart: فیلدها + فایل icon اختیاری) ----------
@router.post("/", response_model=categoryResponse)
def create_category(
    category_data: categoryCreate = Depends(categoryCreate.as_form),
    icon: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin")),
    category_service: CategoryService = Depends(get_category_service),
):
    return category_service.create_category(db, category_data, icon)


@router.put("/{category_id}", response_model=categoryResponse)
def update_category(
    category_id: int,
    category_data: categoryUpdate = Depends(categoryUpdate.as_form),
    icon: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin")),
    category_service: CategoryService = Depends(get_category_service),
):
    updated_category = category_service.update_category(
        db, category_id, category_data, icon
    )
    if not updated_category:
        raise NotFoundException("Category")
    return updated_category


@router.delete("/{category_id}/icon", response_model=categoryResponse)
def delete_category_icon(
    category_id: int,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin")),
    category_service: CategoryService = Depends(get_category_service),
):
    category = category_service.delete_category_icon(db, category_id)
    if not category:
        raise NotFoundException("Category")
    return category


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin")),
    category_service: CategoryService = Depends(get_category_service),
):
    success = category_service.delete_category(db, category_id)
    if not success:
        raise NotFoundException("Category")
    return {"message": "Category deleted successfully"}
