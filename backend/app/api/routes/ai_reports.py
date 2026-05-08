from fastapi import APIRouter, HTTPException, Query, Request, BackgroundTasks
from app.core.limiter import limiter
from typing import Dict, Any, List
from app.ai.report_generator import report_generator
from app.ai.root_cause_engine import root_cause_engine
from app.ai.recommendation_engine import recommendation_engine
from app.ai.lineage_explainer import lineage_explainer
from pydantic import BaseModel

router = APIRouter(prefix="/ai", tags=["AI Intelligence"])

class ReportRequest(BaseModel):
    node: str
    node_type: str = "Table"

from app.worker import generate_ai_report_task
from app.core.database import SessionLocal
from app.models.ai_report import AIReport
import uuid

@router.post("/report/async")
@limiter.limit("5/minute")
async def trigger_async_report(request: Request, report_req: ReportRequest, background_tasks: BackgroundTasks):
    """
    Trigger an AI impact report generation in the background.
    """
    try:
        db = SessionLocal()
        # Create a report ID
        report_id = str(uuid.uuid4())
        
        # Initialize the record
        new_report = AIReport(
            id=report_id, 
            node_name=report_req.node, 
            node_type=report_req.node_type,
            status="PENDING"
        )
        db.add(new_report)
        db.commit()
        db.close()
        
        # Trigger task with the same ID
        background_tasks.add_task(
            generate_ai_report_task,
            task_id=report_id,
            node_name=report_req.node,
            node_type=report_req.node_type
        )
        
        return {"status": "triggered", "report_id": report_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/report/{report_id}")
async def get_report_status(report_id: str):
    """
    Get the status and result of an async AI report.
    """
    db = SessionLocal()
    report = db.query(AIReport).filter(AIReport.id == report_id).first()
    db.close()
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    return {
        "id": report.id,
        "status": report.status,
        "severity": report.severity,
        "score": report.score,
        "report_markdown": report.report_markdown,
        "error": report.error,
        "created_at": report.created_at
    }

@router.post("/report")
@limiter.limit("2/minute")
async def generate_report(request: Request, report_req: ReportRequest):
    """
    Generate a full AI impact report for a node.
    """
    try:
        report = await report_generator.generate_impact_report(report_req.node, report_req.node_type)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/root-cause")
async def get_root_cause(node: str, node_type: str = "Table"):
    """
    Trace origin systems and lineage paths.
    """
    return root_cause_engine.trace_origin(node, node_type)

@router.get("/recommendations/{node}")
async def get_recommendations(node: str, severity: str = "Low", impact_count: int = 0):
    """
    Get actionable recommendations for a node.
    """
    return {
        "node": node,
        "recommendations": recommendation_engine.get_recommendations(node, severity, impact_count)
    }

@router.get("/explain/{node}")
async def explain_lineage(node: str, node_type: str = "Table"):
    """
    Get a natural language explanation of the data flow.
    """
    return {
        "node": node,
        "explanation": lineage_explainer.explain_flow(node, node_type)
    }
