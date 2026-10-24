from sqlalchemy.orm import Session
from app.models.discount import Discount
from app.repositories.base import CRUDBase
from app.Schema.discount import DiscountCreate, DiscountUpdate
from app.exceptions import InternalServerException, NotFoundException
import logging
# [Cline] Added: logging import.
from fastapi import HTTPException
# [Cline] Added: HTTPException import for re-raising known HTTP errors.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


class DiscountService:

    def __init__(self ,  repo  : CRUDBase[Discount ,  DiscountCreate , DiscountUpdate]):
        self.repo = repo


    def create_discount(
        self,
        db: Session,
        data: DiscountCreate
    ):
        try:
            result = self.repo.create(
                db,
                data
            )
            logger.info("discount created id=%s", result.id)
            return result

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create discount")
            raise InternalServerException(
                "cant create discount"
            )


    def get_discounts(
        self,
        db: Session
    ):
        try:
            return self.repo.get_all(
                db
            )

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get discounts")
            raise InternalServerException(
                "cant get discounts"
            )


    def get_discount(
        self,
        db: Session,
        discount_id: int
    ):
        try:
            return self.repo.get(
                db,
                discount_id
            )

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get discount id=%s", discount_id)
            raise InternalServerException(
                "cant get discount"
            )


    def update_discount(
        self,
        db: Session,
        discount_id: int,
        data: DiscountUpdate
    ):
        try:

            discount = self.repo.get(
                db,
                discount_id
            )

            if not discount:
                # [Cline] Added: explicit not-found handling (previously crashed on .update of None).
                raise NotFoundException(entity="discount")

            result = self.repo.update(
                db,
                discount,
                data
            )
            logger.info("discount updated id=%s", discount_id)
            return result

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to update discount id=%s", discount_id)
            raise InternalServerException(
                "cant update discount"
            )


    def delete_discount(
        self,
        db: Session,
        discount_id: int
    ):
        try:

            discount = self.repo.get(
                db,
                discount_id
            )

            if not discount:
                # [Cline] Added: explicit not-found handling (previously crashed on .id of None).
                raise NotFoundException(entity="discount")

            result = self.repo.delete(
                db,
                discount.id
            )
            logger.info("discount deleted id=%s", discount_id)
            return result

        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to delete discount id=%s", discount_id)
            raise InternalServerException(
                "cant delete discount"
            )