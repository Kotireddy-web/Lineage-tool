import uuid
from sqlalchemy import Column, String, DateTime, JSON
from datetime import datetime
from app.core.database import Base, GUID

class Job(Base):
    __tablename__ = "jobs"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    status = Column(String(50), default="PENDING") # PENDING, PROCESSING, COMPLETED, FAILED
    task_id = Column(String(255), nullable=True) # Background task ID
    upload_id = Column(GUID(), nullable=True)
    result = Column(JSON, nullable=True)
    error = Column(String(1000), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
