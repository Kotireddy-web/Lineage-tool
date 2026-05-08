import uuid
from sqlalchemy import Column, String, DateTime, JSON, Text, Float
from datetime import datetime
from app.core.database import Base, GUID

class AIReport(Base):
    __tablename__ = "ai_reports"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    node_name = Column(String(255), index=True)
    node_type = Column(String(50))
    severity = Column(String(50))
    score = Column(Float)
    blast_radius = Column(Text) # JSON string of affected nodes or summary
    report_markdown = Column(Text)
    status = Column(String(50), default="PENDING") # PENDING, PROCESSING, COMPLETED, FAILED
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
