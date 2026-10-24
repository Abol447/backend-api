
from app.models.role import Role
from sqlalchemy.orm import Session as session
import logging
# [Cline] Added: logging import (logging was missing in this service).
from fastapi import HTTPException
# [Cline] Added: HTTPException import so known HTTP errors are re-raised untouched.
from app.exceptions import InternalServerException
# [Cline] Added: InternalServerException import for the new error handling.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger, same pattern as payment_service.py.

def create_role(db : session, role ) : 
    # [Cline] Changed: wrapped body in try/except with logging + InternalServerException (was unprotected).
    try:
        new_role = Role(
            name = role.name)
        db.add(new_role)
        db.commit()
        db.refresh(new_role)
        logger.info("role created id=%s", new_role.id)
        return new_role
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to create role")
        raise InternalServerException(message="failed to create role")

def get_roles (db : session) : 
    # [Cline] Changed: wrapped body in try/except with logging + InternalServerException (was unprotected).
    try:
        return db.query(Role).all()
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to get roles")
        raise InternalServerException(message="failed to get roles")

def get_role_by_id (db : session, role_id) : 
    # [Cline] Changed: wrapped body in try/except with logging + InternalServerException (was unprotected).
    try:
        return db.query(Role).filter(Role.id == role_id).first()
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to get role id=%s", role_id)
        raise InternalServerException(message="failed to get role")

def update_role (db : session, role_id, role) : 
    # [Cline] Changed: wrapped body in try/except with logging + InternalServerException (was unprotected).
    try:
        existing_role = db.query(Role).filter(Role.id == role_id).first()
        if existing_role:
            existing_role.name = role.name
            db.commit()
            db.refresh(existing_role)
            logger.info("role updated id=%s", role_id)
            return existing_role
        logger.warning("update_role: role id=%s not found", role_id)
        return None
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to update role id=%s", role_id)
        raise InternalServerException(message="failed to update role")

def delete_role (db : session, role_id) :
    # [Cline] Changed: wrapped body in try/except with logging + InternalServerException (was unprotected).
    try:
        existing_role = db.query(Role).filter(Role.id == role_id).first()
        if existing_role:
            db.delete(existing_role)
            db.commit()
            logger.info("role deleted id=%s", role_id)
            return True
        logger.warning("delete_role: role id=%s not found", role_id)
        return False
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to delete role id=%s", role_id)
        raise InternalServerException(message="failed to delete role")