from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from typing import Dict, Any
from app.ai.report_generator import report_generator
from app.ai.export_service import export_service
import os
import uuid

router = APIRouter(prefix="/exports", tags=["Exports"])

EXPORT_DIR = "temp_exports"
if not os.path.exists(EXPORT_DIR):
    os.makedirs(EXPORT_DIR)

def cleanup_file(path: str):
    if os.path.exists(path):
        os.remove(path)

@router.post("/pdf")
async def export_pdf(node: str, node_type: str = "Table", background_tasks: BackgroundTasks = None):
    """
    Generate and download a PDF impact report.
    """
    try:
        report = await report_generator.generate_impact_report(node, node_type)
        file_id = str(uuid.uuid4())
        file_path = os.path.join(EXPORT_DIR, f"impact_report_{file_id}.pdf")
        
        success = export_service.export_to_pdf(report, file_path)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to generate PDF")
            
        if background_tasks:
            background_tasks.add_task(cleanup_file, file_path)
            
        return FileResponse(
            file_path, 
            filename=f"lineageiq_report_{node}.pdf",
            media_type="application/pdf"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/markdown")
async def export_markdown(node: str, node_type: str = "Table"):
    """
    Generate and return markdown content for the report.
    """
    try:
        report = await report_generator.generate_impact_report(node, node_type)
        md_content = export_service.export_to_markdown(report)
        return {"markdown": md_content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
