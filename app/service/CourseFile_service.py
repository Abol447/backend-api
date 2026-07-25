from app.models.course_file import  CourseFile
from app.Schema.course_file import CourseFileCreate, CourseUpdate
from app.repositories.base import CRUDBase
from sqlalchemy.orm import Session
from app.exceptions import BadRequestException , InternalServerException
from app.service.storage.local_storage import LocalStorage
from fastapi import HTTPException


class CourseFile_service () :

    def __init__(self , repo : CRUDBase [CourseFile , CourseFileCreate , CourseUpdate]):
        self.repo = repo

    def create (self , db : Session , file_data : CourseFileCreate ,  file_url):
        try : 
              if file_url is None : 
                   raise BadRequestException(
                        message="you have to insert file")
              storage = LocalStorage()
              file_data.course_file = storage.save(file_url)
              return self.repo.create(db, file_data)
        except  HTTPException :
            raise
        except Exception as e  : 
            print (e)
            raise InternalServerException("cant create course_file")

    def get_all (self , db:Session ) : 
        try : 
            return self.get_all(db)
        except Exception as e : 
            print (e)
            raise InternalServerException("cant get course_files")

    def delete (self , db:Session , CourseFile_id : int):
        try : 
            return self.delete(db , CourseFile_id)
        except Exception as e : 
            print (e)
            raise InternalServerException("cant delete  course_file")
        
         
