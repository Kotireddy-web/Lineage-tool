import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, JSON
from datetime import datetime
from app.core.database import Base, GUID

class ParsedQuery(Base):
    __tablename__ = "parsed_queries"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    upload_id = Column(GUID(), ForeignKey("uploads.id"))
    raw_sql = Column(Text)
    parsed_json = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
