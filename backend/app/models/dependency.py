import uuid
from sqlalchemy import Column, String, DateTime, Integer, JSON
from datetime import datetime
from app.core.database import Base, GUID

class SQLDependency(Base):
    __tablename__ = "sql_dependencies"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    source_table = Column(String(255))
    source_column = Column(String(255))
    target_table = Column(String(255))
    target_column = Column(String(255))
    transformation_type = Column(String(100))
    transformation_metadata = Column(JSON, nullable=True)
    depth = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
