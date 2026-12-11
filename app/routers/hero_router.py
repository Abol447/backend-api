from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.hero_section import HeroSection
from fastapi import UploadFile
from app.repositories.base import CRUDBase
from app.core.database import get_db
from app.dependencies.auth import require_roles
from app.Schema.hero_sections import HeroCreate, HeroUpdate, HeroResponse
from app.service.HeroSection_service import hero_service

router = APIRouter(
    prefix="/heroes",
    tags=["Hero"],
)

def get_hero_service ():
    repo = CRUDBase(HeroSection)
    return hero_service(repo)


@router.get("/", response_model=list[HeroResponse])
def get_all_heroes(
    active_only: bool = False,
    db: Session = Depends(get_db),
    hero_service : hero_service = Depends(get_hero_service)
):
    return hero_service.get_all(db, active_only=active_only)


@router.get("/{hero_id}", response_model=HeroResponse)
def get_hero(
    hero_id: int,
    db: Session = Depends(get_db),
    hero_service : hero_service = Depends(get_hero_service)

):
    return hero_service .get(db, hero_id)


@router.post(
    "/",
    response_model=HeroResponse,
    # dependencies=[Depends(require_roles("admin"))],
)
def create_hero(
    hero: HeroCreate = Depends(HeroCreate.as_form),
    db: Session = Depends(get_db),
    hero_service : hero_service = Depends(get_hero_service)

):
    return hero_service.create(db, hero , hero.image)


@router.put(
    "/{hero_id}",
    response_model=HeroResponse,
    # dependencies=[Depends(require_roles("admin"))],
)
def update_hero(
    hero_id: int,
    hero: HeroUpdate = Depends(HeroUpdate.as_form),
    db: Session = Depends(get_db),
    hero_service : hero_service = Depends(get_hero_service)

):
    return hero_service.update(db, hero_id, hero , hero.image )


@router.delete(
    "/{hero_id}",
    # dependencies=[Depends(require_roles("admin"))],
)
def delete_hero(
    hero_id: int,
    db: Session = Depends(get_db),
    service: hero_service = Depends(get_hero_service),
):
    service.delete(db, hero_id)

    return {
        "message": "Hero deleted successfully."
    }
