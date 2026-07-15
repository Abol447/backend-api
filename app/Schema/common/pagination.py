from pydantic import BaseModel , Field
from typing import Generic, TypeVar


class PaginationParams(BaseModel) : 
    page  : int = Field(default=1 , ge=1)
    page_size : int = Field (default=12 , ge= 1 , le=100)



T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool