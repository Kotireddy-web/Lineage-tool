import uuid
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base, GUID

class TableRegistry(Base):
    __tablename__ = "tables_registry"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    table_name = Column(String(255), nullable=False)
    schema_name = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    columns = relationship("ColumnRegistry", back_populates="table", cascade="all, delete-orphan")

class ColumnRegistry(Base):
    __tablename__ = "columns_registry"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    table_id = Column(GUID(), ForeignKey("tables_registry.id"))
    column_name = Column(String(255), nullable=False)
    data_type = Column(String(100), nullable=True)
    nullable = Column(Boolean, default=True)

    table = relationship("TableRegistry", back_populates="columns")
