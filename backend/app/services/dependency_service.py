from sqlalchemy.orm import Session
from app.models.dependency import SQLDependency
from typing import List, Dict, Any

class DependencyService:
    def __init__(self, db: Session):
        self.db = db

    def store_dependencies(self, dependencies: List[Dict[str, Any]]):
        for dep in dependencies:
            db_dep = SQLDependency(
                source_table=dep.get("source_table"),
                source_column=dep.get("source_column"),
                target_table=dep.get("target_table"),
                target_column=dep.get("target_column"),
                transformation_type=dep.get("transformation_type"),
                transformation_metadata=dep.get("transformation_metadata"),
                depth=dep.get("depth", 1)
            )
            self.db.add(db_dep)
        self.db.commit()

    def get_lineage(self, table_name: str) -> Dict[str, List[str]]:
        upstream = self.db.query(SQLDependency.source_table).filter(
            SQLDependency.target_table == table_name
        ).distinct().all()
        
        downstream = self.db.query(SQLDependency.target_table).filter(
            SQLDependency.source_table == table_name
        ).distinct().all()

        return {
            "table": table_name,
            "upstream": [r[0] for r in upstream if r[0]],
            "downstream": [r[0] for r in downstream if r[0]]
        }
