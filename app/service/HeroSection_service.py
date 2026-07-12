from app.models.hero_section import HeroSection 
from app.Schema.hero_sections import HeroCreate , HeroUpdate 
from app.repositories.base import CRUDBase
from sqlalchemy.orm import Session 
from app.service.storage.local_storage import LocalStorage
from app.exceptions import HTTPException , NotFoundException , InternalServerException 

class hero_service :

    def __init__(self , repo : CRUDBase[HeroSection , HeroCreate , HeroUpdate]):
         self.repo =repo
        
    def create (self , db:Session , hero_data : HeroCreate , image):
         try : 
            local = LocalStorage()    
            try :
                image_url = local.save(image , "uploads")
            except Exception as e :
                print(e)
                raise InternalServerException("failed to upload hero image")  
            hero_data.image  = image_url
            return self.repo.create(db , hero_data)
         except Exception  as e : 
              raise InternalServerException ("failed to create hero_section")
    
    def update (self , db : Session , hero_id : int , hero_data : HeroUpdate , image ) :
        try : 
            hero = self.get(db , hero_id)
            if image :         
                local = LocalStorage()    
                try :
                    image_url = local.save(image , "uploads")
                    local.delete(hero.image)
                    hero_data.image = image_url
                except Exception as e :
                    print(e)
                    raise InternalServerException("failed to upload hero image")
            return self.repo.update(db ,  hero , hero_data)
        except Exception as e  : 
              raise InternalServerException ("failed to get hero ")    
        
    
    def get (self , db : Session , hero_id : int ): 
         try : 
            hero = self.repo.get(db , hero_id )
            if not hero : 
                raise NotFoundException("hero_section")
            return hero  
         except HTTPException : 
              raise
         except Exception as e  : 
              raise InternalServerException ("failed to get hero ")   

    def get_all (self , db : Session ) :      
        try :
            return self.repo.get_all(db)
        except Exception as e :
            raise InternalServerException ("failed to get all hero_sections")

    def delete(self, db, hero_id: int):
        storage = LocalStorage()
        hero = self.get(db,hero_id)
        if hero.image :
            try : 
                if not storage.delete(hero.image) :
                    raise
            except Exception as e  :
                print (e)
                raise InternalServerException("failed to delete hero image")
        return self.repo.delete(db , hero_id) 