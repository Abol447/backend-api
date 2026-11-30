from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user
from app.core.database import get_db
from app.repositories.wishList_repository import WishListRepo
from app.models.wishlist import Wishlist
from app.Schema.wishlist import (
    WishlistCreate,
    WishlistUpdate,
    WishlistResponse,
    wishlistcourseResponse,
)
from app.service.whishlist_service import WishlistService
from app.exceptions import UnauthorizedException

router = APIRouter(prefix="/wishlists", tags=["Wishlists"])


def get_wishlist_service() -> WishlistService:
    repo = WishListRepo()
    return WishlistService(repo)


@router.post("/", response_model=WishlistResponse, status_code=status.HTTP_201_CREATED)
def create_wishlist(
    course_id: int,
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: WishlistService = Depends(get_wishlist_service),
):
    return service.create_wishlist(db, course_id, user["sub"])


@router.get("/me", response_model=list[WishlistResponse])
def get_wishlists_by_user(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    service: WishlistService = Depends(get_wishlist_service),
):
    if user is None:
        raise UnauthorizedException()
    return service.get_wishlists_by_user(db, user["sub"])


@router.get("/{wishlist_id}", response_model=WishlistResponse)
def get_wishlist(
    wishlist_id: int,
    db: Session = Depends(get_db),
    service: WishlistService = Depends(get_wishlist_service),
    user: dict = Depends(get_current_user),
):
    return service.get_wishlist(db, wishlist_id, int(user["sub"]))


@router.get("/me/courses", response_model=list[wishlistcourseResponse])
def get_wishlist_course(
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
    service: WishlistService = Depends(get_wishlist_service),
):
    return service.get_wishlist_course(db, user["sub"])


@router.put("/{wishlist_id}", response_model=WishlistResponse)
def update_wishlist(
    wishlist_id: int,
    wishlist_data: WishlistUpdate,
    db: Session = Depends(get_db),
    service: WishlistService = Depends(get_wishlist_service),
    user: dict = Depends(get_current_user),
):
    return service.update(db, wishlist_id, wishlist_data, int(user["sub"]))


@router.delete("/", status_code=status.HTTP_204_NO_CONTENT)
def delete_wishlist(
    wishlist_id: int,
    db: Session = Depends(get_db),
    service: WishlistService = Depends(get_wishlist_service),
    user: dict = Depends(get_current_user),
):
    service.delete(db, wishlist_id, int(user["sub"]))
