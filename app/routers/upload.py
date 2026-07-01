from fastapi import APIRouter, UploadFile, File, Depends
from app.service.storage.local_storage import LocalStorage

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)


def get_upload_service():
    return LocalStorage()


@router.post("/image")
def upload_image(
    file: UploadFile = File(...),
    service: LocalStorage = Depends(get_upload_service)
):
    return service.save(file , "uploads")
