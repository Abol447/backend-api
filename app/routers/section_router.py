from app.models.section import CourseSection
from app.repositories.base import CRUDBase
from app.Schema.section import CourseSectionCreate , CourseSectionResponse , CourseSectionUpdate , UpdateOrder
from app.core.database import get_db
from app.service.section_service import SectionService
from fastapi import APIRouter , Depends
from sqlalchemy.orm import Session

router = APIRouter (
    prefix ="/section",
    tags = ["section"]
)

def get_service_section ():
    repo = CRUDBase(CourseSection)
    return SectionService(repo)


@router.post("/" ,   response_model= CourseSectionResponse)
def create_section(
    section_data : CourseSectionCreate, 
    db : Session = Depends(get_db),
    service :SectionService = Depends(get_service_section)
):
    return service.create_section(db,section_data)

@router.get("/" , response_model= list[CourseSectionResponse])
def get_section (
    db : Session = Depends(get_db),
    service :SectionService = Depends(get_service_section)
):
    return service.get_sections(db)

@router.get("/id" , response_model=CourseSectionResponse)
def get_section_by_id(
    section_id : int ,
    db : Session = Depends(get_db),
    service :SectionService = Depends(get_service_section)
):
    return service.get_section(db,section_id)

@router.delete("/id" ,response_model=CourseSectionResponse)
def delete_section(
    section_id : int ,
    db : Session = Depends(get_db),
    service :SectionService = Depends(get_service_section)
):
    return service.delete_section(db,section_id)

@router.put("id" , response_model=CourseSectionResponse)
def update_section (
    secttion_id : int ,
    section_data : CourseSectionUpdate,
    service :SectionService = Depends(get_service_section),
    db : Session = Depends(get_db)
):
    return service.update_section(db,secttion_id , section_data)

@router.get("/course_id" , response_model=list[CourseSectionResponse])
def get_section_by_course_id (
    id : int ,
    db : Session = Depends(get_db) , 
    service : SectionService = Depends(get_service_section)
):
    return service.filter_by_course_id(db , id)

@router.post("/update_list_order" , response_model= list[CourseSectionResponse])
def update_section_order(

    data : list[UpdateOrder],
    service : SectionService = Depends(get_service_section),
    db : Session = Depends(get_db)
):
    return service.update_order(db , data)


@router.get("/{section_id}", response_model=CourseSectionResponse)
def get_section_by_path_id(
    section_id: int,
    db: Session = Depends(get_db),
    service: SectionService = Depends(get_service_section),
):
    return service.get_section(db, section_id)


@router.put("/{section_id}", response_model=CourseSectionResponse)
def update_section_by_path_id(
    section_id: int,
    section_data: CourseSectionUpdate,
    db: Session = Depends(get_db),
    service: SectionService = Depends(get_service_section),
):
    return service.update_section(db, section_id, section_data)


@router.delete("/{section_id}", response_model=CourseSectionResponse)
def delete_section_by_path_id(
    section_id: int,
    db: Session = Depends(get_db),
    service: SectionService = Depends(get_service_section),
):
    return service.delete_section(db, section_id)
