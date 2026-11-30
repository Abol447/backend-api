from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models.category import Category
from app.repositories.base import CRUDBase
from app.service.category_service import CategoryService


def test_category_and_its_icon_are_deleted(monkeypatch):
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    removed_icons = []
    monkeypatch.setattr("app.service.category_service.remove_icon", removed_icons.append)

    with Session(engine) as db:
        db.add(Category(id=1, title="Design", slug="design", icon="/static/uploads/categories/icon.svg"))
        db.commit()

        service = CategoryService(CRUDBase(Category))
        assert service.delete_category(db, 1) is True
        assert db.scalar(select(Category).where(Category.id == 1)) is None
        assert removed_icons == ["/static/uploads/categories/icon.svg"]
        assert service.delete_category(db, 1) is False


def test_category_icon_can_be_deleted_independently(monkeypatch):
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    removed_icons = []
    monkeypatch.setattr("app.service.category_service.remove_icon", removed_icons.append)

    with Session(engine) as db:
        db.add(Category(id=1, title="Design", slug="design", icon="/static/uploads/categories/icon.svg"))
        db.commit()

        service = CategoryService(CRUDBase(Category))
        category = service.delete_category_icon(db, 1)
        assert category.icon is None
        assert db.get(Category, 1) is not None
        assert removed_icons == ["/static/uploads/categories/icon.svg"]
        assert service.delete_category_icon(db, 999) is None
