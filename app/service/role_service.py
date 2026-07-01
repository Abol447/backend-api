
from app.models.role import Role
from sqlalchemy.orm import Session as session

def create_role(db : session, role ) : 
    new_role = Role(
        name = role.name)
    db.add(new_role)
    db.commit()
    db.refresh(new_role)
    return new_role

def get_roles (db : session) : 
    return db.query(Role).all()

def get_role_by_id (db : session, role_id) : 
    return db.query(Role).filter(Role.id == role_id).first()

def update_role (db : session, role_id, role) : 
    existing_role = db.query(Role).filter(Role.id == role_id).first()
    if existing_role:
        existing_role.name = role.name
        db.commit()
        db.refresh(existing_role)
        return existing_role
    return None

def delete_role (db : session, role_id) :
    existing_role = db.query(Role).filter(Role.id == role_id).first()
    if existing_role:
        db.delete(existing_role)
        db.commit()
        return True
    return False