from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.parser_schema import PasteSQLRequest, ParserResponse
from app.services.parser_service import ParserService
from app.models.upload import Upload
from app.models.job import Job
from app.services.file_service import FileService
from app.worker import parse_sql_task
import uuid
import os

from app.utils.validators import SQLValidator

router = APIRouter()
file_service = FileService()

@router.post("/paste", response_model=ParserResponse)
async def parse_paste(request: PasteSQLRequest, db: Session = Depends(get_db)):
    SQLValidator.validate_sql(request.sql)
    parser_service = ParserService(db, dialect=request.dialect)
    try:
        results = parser_service.parse_and_extract(request.sql)
        return {"success": True, "message": "SQL parsed successfully", "data": {"results": results}}
    except Exception as e:
        return {"success": False, "message": str(e)}

@router.post("/async/paste")
async def parse_paste_async(request: PasteSQLRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # Create Job record
    job = Job(status="PENDING")
    db.add(job)
    db.commit()
    db.refresh(job)
    
    task_id = str(uuid.uuid4())
    job.task_id = task_id
    db.commit()
    
    background_tasks.add_task(
        parse_sql_task, 
        sql=request.sql, 
        task_id=task_id,
        dialect=request.dialect
    )
    
    return {"job_id": job.id, "task_id": task_id}

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: uuid.UUID, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.id,
        "status": job.status,
        "result": job.result,
        "error": job.error,
        "created_at": job.created_at,
        "updated_at": job.updated_at
    }

@router.post("/parse/{upload_id}", response_model=ParserResponse)
async def parse_upload(upload_id: uuid.UUID, db: Session = Depends(get_db)):
    db_upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not db_upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    
    storage_dir = "uploads_storage"
    target_file = None
    for f in os.listdir(storage_dir):
        if f.startswith(str(upload_id)):
            target_file = os.path.join(storage_dir, f)
            break
    
    if not target_file:
        raise HTTPException(status_code=404, detail="Physical file not found")
        
    sql_content = file_service.read_file(target_file)
    parser_service = ParserService(db, dialect=db_upload.dialect or "postgres")
    
    try:
        results = parser_service.parse_and_extract(sql_content, upload_id=upload_id)
        return {"success": True, "message": "Upload parsed successfully", "data": {"results": results}}
    except Exception as e:
        return {"success": False, "message": str(e)}
