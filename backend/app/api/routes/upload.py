from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.upload import Upload
from app.schemas.upload_schema import MultiUploadResponse
from app.services.file_service import FileService
from typing import List
import uuid

from app.utils.validators import SQLValidator

router = APIRouter()
file_service = FileService()

@router.post("/sql", response_model=MultiUploadResponse)
async def upload_sql(background_tasks: BackgroundTasks, files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    from app.worker import parse_sql_task
    from app.models.job import Job

    upload_ids = []
    for file in files:
        SQLValidator.validate_file_extension(file.filename)
        file_path = await file_service.save_file(file)
        
        db_upload = Upload(
            filename=file.filename,
            upload_type="file"
        )
        db.add(db_upload)
        db.commit()
        db.refresh(db_upload)
        upload_ids.append(db_upload.id)

        # Trigger parser task
        with open(file_path, "r", encoding="utf-8") as f:
            sql_content = f.read()
        
        task_id = str(uuid.uuid4())
        job = Job(upload_id=db_upload.id, status="PENDING", task_id=task_id)
        db.add(job)
        db.commit()
        db.refresh(job)

        background_tasks.add_task(
            parse_sql_task, 
            sql=sql_content, 
            task_id=task_id,
            upload_id=str(db_upload.id)
        )
    
    return {"success": True, "upload_ids": upload_ids}

@router.post("/ddl", response_model=MultiUploadResponse)
async def upload_ddl(files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    # Similar to SQL but marked as DDL
    upload_ids = []
    for file in files:
        file_path = await file_service.save_file(file)
        db_upload = Upload(
            filename=file.filename,
            upload_type="ddl"
        )
        db.add(db_upload)
        db.commit()
        db.refresh(db_upload)
        upload_ids.append(db_upload.id)
    
    return {"success": True, "upload_ids": upload_ids}
