import os
import uuid
from fastapi import UploadFile


class LocalStorage:

    def __init__(self, base_path: str = "static/uploads", base_url: str = "/static/uploads"):
        self.base_path = base_path
        self.base_url = base_url

    def save(self, file: UploadFile, folder: str) -> str:

        ext = ""
        if file.filename and "." in file.filename:
            ext = file.filename.rsplit(".", 1)[-1]

        unique_name = f"{uuid.uuid4()}"
        if ext:
            unique_name = f"{unique_name}.{ext}"

        save_dir = os.path.join(self.base_path, folder)
        os.makedirs(save_dir, exist_ok=True)

        file_path = os.path.join(save_dir, unique_name)

        with open(file_path, "wb") as buffer:
            buffer.write(file.file.read())

        return f"{self.base_url}/{folder}/{unique_name}"
    
    def delete(self, file_url: str) -> bool:

        try:
            file_path = file_url.replace(self.base_url + "/", self.base_path + "/")

            if os.path.exists(file_path):
                os.remove(file_path)
                return True

            return False

        except Exception:
            return False
    

