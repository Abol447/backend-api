from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.Schema.role import RoleCreate, RoleOut
from app.service import role_service
from app.dependencies.auth import require_roles 


router = APIRouter(
    prefix="/roles",
    tags=["Roles"],
    dependencies=[Depends(require_roles("admin"))]
)



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.post("/", response_model=RoleOut)
def create_role(role: RoleCreate, db: Session = Depends(get_db)):
    return role_service.create_role(db, role)



@router.get("/", response_model=list[RoleOut])
def get_roles(db: Session = Depends(get_db)):
    return role_service.get_roles(db)


@router.get("/{role_id}", response_model=RoleOut)
def get_role(role_id: int, db: Session = Depends(get_db)):
    return role_service.get_role_by_id(db, role_id)


@router.put("/{role_id}", response_model=RoleOut)
def update_role(role_id: int, role: RoleCreate, db: Session = Depends(get_db)):
    return role_service.update_role(db, role_id, role)


@router.delete("/{role_id}")
def delete_role(role_id: int, db: Session = Depends(get_db)):
    success = role_service.delete_role(db, role_id)
    return {"message": "deleted" if success else "not found"}