import os
from fastapi import UploadFile
from typing import List
import uuid

class FileService:
    UPLOAD_DIR = "uploads_storage"

    def __init__(self):
        if not os.path.exists(self.UPLOAD_DIR):
            os.makedirs(self.UPLOAD_DIR)

    async def save_file(self, file: UploadFile) -> str:
        file_id = str(uuid.uuid4())
        extension = file.filename.split('.')[-1]
        file_path = os.path.join(self.UPLOAD_DIR, f"{file_id}.{extension}")
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
            
        return file_path

    def read_file(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
