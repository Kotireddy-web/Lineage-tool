from sqlalchemy.orm import Session
from app.models.schema import TableRegistry, ColumnRegistry
from typing import List, Dict, Any
import uuid

class SchemaRegistryService:
    def __init__(self, db: Session):
        self.db = db

    def register_table(self, table_name: str, schema_name: str = None) -> TableRegistry:
        table = self.db.query(TableRegistry).filter(
            TableRegistry.table_name == table_name,
            TableRegistry.schema_name == schema_name
        ).first()
        
        if not table:
            table = TableRegistry(table_name=table_name, schema_name=schema_name)
            self.db.add(table)
            self.db.commit()
            self.db.refresh(table)
        return table

    def register_column(self, table_id: uuid.UUID, column_name: str, data_type: str = None, nullable: bool = True):
        column = self.db.query(ColumnRegistry).filter(
            ColumnRegistry.table_id == table_id,
            ColumnRegistry.column_name == column_name
        ).first()

        if not column:
            column = ColumnRegistry(
                table_id=table_id,
                column_name=column_name,
                data_type=data_type,
                nullable=nullable
            )
            self.db.add(column)
            self.db.commit()
        return column
