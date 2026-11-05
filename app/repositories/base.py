from typing import TypeVar, Generic, Type, List, Optional, Dict, Any
from sqlalchemy.orm import Session
from pydantic import BaseModel
from sqlalchemy.orm import DeclarativeBase

ModelType = TypeVar("ModelType", bound=DeclarativeBase)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel, default=BaseModel)

UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel, default=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):

    def __init__(self, model: Type[ModelType]):
        self.model = model

    # -------------------------
    # GET BY ID
    # -------------------------
    def get(self, db: Session, id: int) -> Optional[ModelType]:
        return (
            db.query(self.model)
            .filter(
                self.model.id == id, getattr(self.model, "is_deleted", False) == False
            )
            .first()
        )

    # -------------------------
    # GET ALL (NON-DELETED)
    # -------------------------
    def get_all(self, db: Session) -> List[ModelType]:
        return (
            db.query(self.model)
            .filter(getattr(self.model, "is_deleted", False) == False)
            .all()
        )

    # -------------------------
    # CREATE
    # -------------------------
    def create(
        self, db: Session, obj_in: CreateSchemaType, auto_commit: bool = True
    ) -> ModelType:
        db_obj = self.model(**obj_in.model_dump())

        db.add(db_obj)
        if auto_commit:
            db.commit()
            db.refresh(db_obj)
        else:
            db.flush()
        return db_obj

    # -------------------------
    # UPDATE (SAFE PATCH STYLE)
    # -------------------------
    def update(
        self, db: Session, db_obj: ModelType, obj_in: UpdateSchemaType | Dict[str, Any]
    ) -> ModelType:

        data = (
            obj_in.model_dump(exclude_unset=True)
            if isinstance(obj_in, BaseModel)
            else obj_in
        )

        for field, value in data.items():
            if hasattr(db_obj, field) and value is not None:
                setattr(db_obj, field, value)

        db.commit()
        db.refresh(db_obj)

        return db_obj

    # -------------------------
    # SOFT DELETE (IMPORTANT)
    # -------------------------
    def delete(self, db: Session, id: int) -> Optional[ModelType]:
        obj = db.query(self.model).filter(self.model.id == id).first()

        if not obj:
            return None

        # soft delete
        if hasattr(obj, "is_deleted"):
            obj.is_deleted = True
        else:
            # fallback (if model doesn't support soft delete)
            db.delete(obj)

        db.commit()

        return obj

    # -------------------------
    # RESTORE (BONUS - REAL WORLD USEFUL)
    # -------------------------
    def restore(self, db: Session, id: int) -> Optional[ModelType]:
        obj = (
            db.query(self.model)
            .filter(
                self.model.id == id, getattr(self.model, "is_deleted", False) == True
            )
            .first()
        )

        if not obj:
            return None

        obj.is_deleted = False
        db.commit()
        db.refresh(obj)

        return obj

    # -------------------------
    # FILTER GENERIC
    # -------------------------
    def filter_by(self, db: Session, **filters) -> List[ModelType]:
        query = db.query(self.model)

        if hasattr(self.model, "is_deleted"):
            query = query.filter(self.model.is_deleted == False)

        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)

        return query.all()
