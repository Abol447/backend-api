from app.repositories.base import CRUDBase
from app.models.category import Category
from app.Schema.category import categoryCreate, categoryUpdate
import logging
# [Cline] Added: logging import.
from fastapi import HTTPException
# [Cline] Added: HTTPException import for re-raising known HTTP errors.
from app.exceptions import InternalServerException
# [Cline] Added: InternalServerException import for error handling.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.



class CategoryService:
    def __init__(self, repo: CRUDBase[Category, categoryCreate, categoryUpdate]):
        self.repo = repo

    def get_category(self, db, category_id: int):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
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
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            return self.repo.get_all(db)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get categories")
            raise InternalServerException(message="failed to get categories")

    def create_category(self, db, category_data: categoryCreate):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            category = self.repo.create(db, category_data)
            logger.info("category created id=%s", category.id)
            return category
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to create category")
            raise InternalServerException(message="failed to create category")

    def update_category(self, db, category_id: int, category_data: categoryUpdate):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            db_category = self.repo.get(db, category_id)
            if not db_category:
                logger.warning("update_category: category id=%s not found", category_id)
                return None
            update_data = category_data.model_dump(exclude_unset=True)
            category = self.repo.update(db, db_category, update_data)
            logger.info("category updated id=%s", category_id)
            return category
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to update category id=%s", category_id)
            raise InternalServerException(message="failed to update category")

    def delete_category(self, db, category_id: int):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            db_category = self.repo.get(db, category_id)
            if not db_category:
                logger.warning("delete_category: category id=%s not found", category_id)
                return False
            result = self.repo.delete(db, db_category)
            logger.info("category deleted id=%s", category_id)
            return result
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete category id=%s", category_id)
            raise InternalServerException(message="failed to delete category")

    def get_category_by_parent_id(self, db, parent_id: int):
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            return self.repo.filter_by(db, parent_id=parent_id)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get categories by parent id=%s", parent_id)
            raise InternalServerException(message="failed to get categories by parent id")
    