import uuid
from sqlalchemy import Column, String, DateTime
from datetime import datetime
from app.core.database import Base, GUID

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    filename = Column(String(255), nullable=True)
    dialect = Column(String(100), nullable=True)
    upload_type = Column(String(50)) # 'file', 'ddl', 'paste'
    created_at = Column(DateTime, default=datetime.utcnow)
