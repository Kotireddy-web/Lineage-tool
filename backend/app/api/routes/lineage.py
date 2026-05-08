from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.lineage_schema import LineageDependencyResponse
from app.services.dependency_service import DependencyService

router = APIRouter()

@router.get("/dependencies/{table_name}", response_model=LineageDependencyResponse)
async def get_dependencies(table_name: str, db: Session = Depends(get_db)):
    dep_service = DependencyService(db)
    lineage = dep_service.get_lineage(table_name)
    return lineage
