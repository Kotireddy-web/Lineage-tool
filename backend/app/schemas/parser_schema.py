from pydantic import BaseModel
from typing import Optional, Dict, Any

class PasteSQLRequest(BaseModel):
    sql: str
    dialect: Optional[str] = "postgres"

class ParserResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
