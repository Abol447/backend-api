from app.Schema.review import CourseReviewCreate, CourseReviewUpdate, CourseReviewResponse
from app.models.review import CourseReview
from app.routers.role_router import get_db
from app.service.review_service import CourseReviewService
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user, require_roles
from app.repositories.base import CRUDBase
from app.exceptions import NotFoundException
from app.models.course_access import  CourseAccess
from app.service.accsess_service import AccessService

router = APIRouter(
    prefix="/review",
    tags=["review"]
)

def get_access_service():
    repo = CRUDBase(CourseAccess)
    return AccessService(repo)


def get_review_service():
    repo = CRUDBase(CourseReview)
    return CourseReviewService(repo)

@router.post("/", response_model=CourseReviewResponse)
def create_review(
    review_data: CourseReviewCreate,
    db: Session = Depends(get_db),
    user : dict = Depends(get_current_user),
    access_service : AccessService = Depends(get_access_service),
    service: CourseReviewService = Depends(get_review_service)
):
    return service.create_review(db, review_data , user["sub"] , access_service)

@router.get("/", response_model=list[CourseReviewResponse])
def get_reviews(
    service: CourseReviewService = Depends(get_review_service),
    db: Session = Depends(get_db)
):
    review = service.get_reviews(db)
    if not review:
        raise NotFoundException(detail="No reviews found")
    
    return review

@router.get("/{review_id}", response_model=CourseReviewResponse)
def get_review(
    review_id: int,
    service: CourseReviewService = Depends(get_review_service),
    db: Session = Depends(get_db)
):
    review = service.get_review(db, review_id)
    if not review:
        raise NotFoundException(entity="Review")
    return review

@router.put("/{review_id}", response_model=CourseReviewResponse)
def update_review(
    review_id: int,
    review_data: CourseReviewUpdate,
    db: Session = Depends(get_db),

    service: CourseReviewService = Depends(get_review_service)
):
    return service.update_review(db, review_id, review_data)

@router.delete("/{review_id}", response_model=CourseReviewResponse)
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    _ : dict = Depends(require_roles(["student"])),
    service: CourseReviewService = Depends(get_review_service)
):
    return service.delete_review(db, review_id)

@router.get("/course/{course_id}", response_model=list[CourseReviewResponse])
def get_reviews_by_course(
    course_id: int,
    service: CourseReviewService = Depends(get_review_service),
    db: Session = Depends(get_db)
):
    reviews = service.filter_reviews_by_course_id(db, course_id)
    if not reviews:
        raise NotFoundException(entity="Review")
    return reviews
