from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import List, Optional

class UploadBase(BaseModel):
    filename: Optional[str] = None
    dialect: Optional[str] = None
    upload_type: str

class UploadCreate(UploadBase):
    pass

class UploadResponse(UploadBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

class MultiUploadResponse(BaseModel):
    success: bool
    upload_ids: List[UUID]
