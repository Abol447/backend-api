from unittest.mock import Mock

import pytest
from fastapi import HTTPException


pytestmark = pytest.mark.usefixtures("api")


def test_wishlist_routes_require_authentication():
    from fastapi.routing import APIRoute
    from app.dependencies.auth import get_current_user
    from app.routers.wishlist_router import router

    for route in router.routes:
        if isinstance(route, APIRoute):
            assert get_current_user in [dependency.call for dependency in route.dependant.dependencies]


def test_wishlist_owner_can_read_update_and_delete():
    from app.Schema.wishlist import WishlistUpdate
    from app.service.whishlist_service import WishlistService

    repo = Mock()
    record = Mock(id=3, user_id=10, course_id=7)
    repo.get.return_value = record
    repo.update.return_value = record
    service = WishlistService(repo)
    db = Mock()

    assert service.get_wishlist(db, 3, 10) is record
    assert service.update(db, 3, WishlistUpdate(course_id=7), 10) is record
    service.delete(db, 3, 10)
    repo.delete.assert_called_once_with(db, 3)


def test_other_user_cannot_read_update_or_delete_wishlist():
    from app.Schema.wishlist import WishlistUpdate
    from app.service.whishlist_service import WishlistService

    repo = Mock()
    repo.get.return_value = Mock(id=3, user_id=10, course_id=7)
    service = WishlistService(repo)
    db = Mock()

    for operation in (
        lambda: service.get_wishlist(db, 3, 11),
        lambda: service.update(db, 3, WishlistUpdate(course_id=8), 11),
        lambda: service.delete(db, 3, 11),
    ):
        with pytest.raises(HTTPException) as error:
            operation()
        assert error.value.status_code == 404
    repo.update.assert_not_called()
    repo.delete.assert_not_called()


def test_duplicate_wishlist_returns_bad_request():
    from app.Schema.wishlist import WishlistCreate, WishlistUpdate
    from app.repositories.wishList_repository import WishListRepo
    from app.service.whishlist_service import WishlistService

    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = Mock()
    with pytest.raises(HTTPException) as error:
        WishListRepo().creat_whishLlist(db, WishlistCreate(course_id=7, user_id=10))
    assert error.value.status_code == 400

    repo = Mock()
    repo.get.return_value = Mock(id=3, user_id=10, course_id=7)
    repo.filter_by.return_value = [Mock(id=4)]
    with pytest.raises(HTTPException) as error:
        WishlistService(repo).update(db, 3, WishlistUpdate(course_id=8), 10)
    assert error.value.status_code == 400
    repo.update.assert_not_called()


def test_empty_wishlist_returns_empty_list():
    from app.service.whishlist_service import WishlistService

    repo = Mock()
    repo.filter_by.return_value = []
    assert WishlistService(repo).get_wishlists_by_user(Mock(), 10) == []
