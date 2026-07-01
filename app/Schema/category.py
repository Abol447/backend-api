from pydantic import BaseModel 

class categoryCreate(BaseModel):
    title: str
    slug: str
    parent_id: int | None = None

class categoryUpdate(BaseModel):
    title: str
    slug: str 
    parent_id: int | None = None

class categoryResponse(BaseModel):
    id: int
    title: str
    slug: str
    parent_id: int | None = None

    class Config:
        orm_mode = True