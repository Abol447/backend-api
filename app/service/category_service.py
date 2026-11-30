import logging

from fastapi import HTTPException, UploadFile

from app.exceptions import InternalServerException, BadRequestException
from app.models.category import Category
from app.repositories.base import CRUDBase
from app.Schema.category import categoryCreate, categoryUpdate
from app.service.category_icon import prepare_icon, remove_icon, store_icon

logger = logging.getLogger(__name__)


def _without_icon(data):
    """آیکون فقط از طریق آپلود فایل ست می‌شه، نه از ورودی کاربر."""
    if "icon" in type(data).model_fields:
        return data.model_copy(update={"icon": None})
    return data


class CategoryService:
    def __init__(self, repo: CRUDBase[Category, categoryCreate, categoryUpdate]):
        self.repo = repo

    def get_category(self, db, category_id: int):
        try:
            category = self.repo.get(db, category_id)
            if not category:
                logger.warning("get_category: category id=%s not found", category_id)
            return category
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get category id=%s", category_id)
            raise InternalServerException(message="failed to get category")

    def get_categories(self, db):
        try:
            return self.repo.get_all(db)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get categories")
            raise InternalServerException(message="failed to get categories")

    def _undo_create(self, db, category, icon_url):
        db.rollback()
        remove_icon(icon_url)
        if category is not None:
            try:
                self.repo.delete(db, category.id)
            except Exception:
                db.rollback()
                logger.exception("failed to undo category creation")

    def create_category(
        self, db, category_data: categoryCreate, icon: UploadFile | None = None
    ):
        category = None
        icon_url = None
        try:
            clean = prepare_icon(icon)
            category_with_same_slug = self.repo.filter_by(db, slug=category_data.slug)
            if len(category_with_same_slug) > 0:
                raise BadRequestException("دسته بندی با این slug وجود دارد ")
            category = self.repo.create(db, _without_icon(category_data))

            if clean is not None:
                icon_url = store_icon(clean)
                category.icon = icon_url
                db.commit()
                db.refresh(category)

            logger.info("category created id=%s", category.id)
            return category
        except HTTPException:
            self._undo_create(db, category, icon_url)
            raise
        except Exception:
            self._undo_create(db, category, icon_url)
            logger.exception("failed to create category")
            raise InternalServerException(message="failed to create category")

    def update_category(
        self,
        db,
        category_id: int,
        category_data: categoryUpdate,
        icon: UploadFile | None = None,
    ):
        new_icon_url = None
        try:
            db_category = self.repo.get(db, category_id)
            if not db_category:
                logger.warning("update_category: category id=%s not found", category_id)
                return None

            clean = prepare_icon(icon)
            old_icon = db_category.icon

            update_data = category_data.model_dump(exclude_unset=True)
            update_data.pop("icon", None)  # از ورودی کاربر قبول نمی‌شه

            if clean is not None:
                new_icon_url = store_icon(clean)
                update_data["icon"] = new_icon_url

            category = self.repo.update(db, db_category, update_data)

            if new_icon_url:
                remove_icon(old_icon)  # آیکون قبلی دیگه لازم نیست

            logger.info("category updated id=%s", category_id)
            return category
        except HTTPException:
            db.rollback()
            remove_icon(new_icon_url)
            raise
        except Exception:
            db.rollback()
            remove_icon(new_icon_url)
            logger.exception("failed to update category id=%s", category_id)
            raise InternalServerException(message="failed to update category")

    # ---------- حذف (فایل آیکون هم پاک می‌شه) ----------
    def delete_category_icon(self, db, category_id: int):
        try:
            category = self.repo.get(db, category_id)
            if category is None:
                return None
            old_icon = category.icon
            if old_icon is None:
                return category
            category.icon = None
            db.commit()
            db.refresh(category)
            remove_icon(old_icon)
            return category
        except HTTPException:
            db.rollback()
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete category icon id=%s", category_id)
            raise InternalServerException(message="failed to delete category icon")

    def delete_category(self, db, category_id: int):
        try:
            db_category = self.repo.get(db, category_id)
            if not db_category:
                logger.warning("delete_category: category id=%s not found", category_id)
                return False

            old_icon = db_category.icon
            result = self.repo.delete(db, category_id)
            remove_icon(old_icon)

            logger.info("category deleted id=%s", category_id)
            return result is not None
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete category id=%s", category_id)
            raise InternalServerException(message="failed to delete category")

    def get_category_by_parent_id(self, db, parent_id: int):
        try:
            return self.repo.filter_by(db, parent_id=parent_id)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get categories by parent id=%s", parent_id)
            raise InternalServerException(
                message="failed to get categories by parent id"
            )
