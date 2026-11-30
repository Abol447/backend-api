import logging
from app.models.wishlist import Wishlist
from app.Schema.wishlist import WishlistCreate, WishlistUpdate
from app.repositories.base import CRUDBase
from app.exceptions import BadRequestException, InternalServerException, NotFoundException
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.repositories.wishList_repository import WishListRepo

logger = logging.getLogger(__name__)


class WishlistService:

    def __init__(self, repo: WishListRepo ):
        self.repo = repo

    def create_wishlist(self, db: Session, course_id: int, user_id: int):
        try:
            return self.repo.creat_whishLlist(
                db,
                WishlistCreate(course_id=course_id, user_id=user_id)
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to create wishlist")
            raise InternalServerException(message="failed to create wishlist")

    def get_wishlist(self, db: Session, wishlist_id: int, user_id: int):
        try:
            wishlist = self.repo.get(db, wishlist_id)
            if not wishlist or wishlist.user_id != user_id:
                raise NotFoundException(entity="wishlist")
            return wishlist
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to get wishlist")
            raise InternalServerException(message="failed to get wishlist")

    def get_wishlists_by_user(self, db: Session, user_id: int):
        try:
            wishlists = self.repo.filter_by(db, user_id = user_id)  
            # if not wishlists:
            #     raise NotFoundException(entity="wishlist")
            return wishlists
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to get wishlists")
            raise InternalServerException(message="failed to get wishlists")

    def delete(self, db, wishlist_id: int, user_id: int):
        try:
            wishlist = self.get_wishlist(db, wishlist_id, user_id)
            logger.info("wishlist deleted id=%s", wishlist_id)
            return self.repo.delete(db, wishlist_id)
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to delete wishlist")
            raise InternalServerException(message="failed to delete wishlist")

    def get_wishlist_course(self , db , user_id ):
        try :
            return self.repo.filter_by(db , user_id = user_id)
        except HTTPException :
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e :
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get wishlist courses for user id=%s", user_id)
            raise InternalServerException("failed to get wishlist courses")

    def update(self, db: Session, wishlist_id: int, wishlist_data: WishlistUpdate, user_id: int):
        try:
            wishlist = self.get_wishlist(db, wishlist_id, user_id)
            if wishlist_data.course_id is not None and wishlist_data.course_id != wishlist.course_id:
                existing = self.repo.filter_by(db, user_id=user_id, course_id=wishlist_data.course_id)
                if existing:
                    raise BadRequestException("this course is already in course wishList")
            return self.repo.update(db, wishlist, wishlist_data)
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to update wishlist")
            raise InternalServerException(message="failed to update wishlist")
