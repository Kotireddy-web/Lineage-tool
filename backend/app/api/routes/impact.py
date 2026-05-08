from fastapi import APIRouter, Query
from app.graph.impact_engine import ImpactEngine
from typing import Optional

router = APIRouter()

@router.get("/analyze")
async def analyze_impact(
    name: str, 
    type: str = Query("Table", enum=["Table", "Column"])
):
    """
    Run impact analysis for a specific node.
    """
    downstream = ImpactEngine.analyze_downstream(name, type)
    upstream = ImpactEngine.analyze_upstream(name, type)
    
    return {
        "summary": downstream,
        "upstream_sources": upstream
    }
