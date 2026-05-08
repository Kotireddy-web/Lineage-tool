from pydantic import BaseModel
from typing import List

class LineageDependencyResponse(BaseModel):
    table: str
    upstream: List[str]
    downstream: List[str]
