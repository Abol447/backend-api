from abc import ABC, abstractmethod
from fastapi import UploadFile

class BaseStorage(ABC):

    @abstractmethod
    def save(self, file: UploadFile, folder: str) -> str:
        pass