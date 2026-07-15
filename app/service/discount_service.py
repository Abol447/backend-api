from sqlalchemy.orm import Session
from app.models.discount import Discount
from app.repositories.base import CRUDBase
from app.Schema.discount import DiscountCreate, DiscountUpdate
from app.exceptions import InternalServerException


class DiscountService:

    def __init__(self ,  repo  : CRUDBase[Discount ,  DiscountCreate , DiscountUpdate]):
        self.repo = repo


    def create_discount(
        self,
        db: Session,
        data: DiscountCreate
    ):
        try:
            return self.repo.create(
                db,
                data
            )

        except Exception as e:
            print(e)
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

        except Exception as e:
            print(e)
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

        except Exception as e:
            print(e)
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

            return self.repo.update(
                db,
                discount,
                data
            )

        except Exception as e:
            print(e)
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

            return self.repo.delete(
                db,
                discount.id
            )

        except Exception as e:
            print(e)
            raise InternalServerException(
                "cant delete discount"
            )