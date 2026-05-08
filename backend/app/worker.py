
from app.core.database import SessionLocal
from app.services.parser_service import ParserService
from app.models.job import Job
from app.models.ai_report import AIReport
from app.ai.report_generator import report_generator
import logging
import asyncio
import json

logger = logging.getLogger("background_worker")

def parse_sql_task(sql: str, task_id: str, upload_id: str = None, dialect: str = "postgres"):
    import time
    start_time = time.time()
    db = SessionLocal()
    job = db.query(Job).filter(Job.task_id == task_id).first()
    
    if job:
        job.status = "PROCESSING"
        db.commit()
    
    try:
        logger.info(f"Starting parse task for upload_id: {upload_id}")
        parser_service = ParserService(db, dialect=dialect)
        
        parse_start = time.time()
        results = parser_service.parse_and_extract(sql, upload_id=upload_id)
        logger.info(f"Parsing and extraction completed in {time.time() - parse_start:.2f}s")
        
        if job:
            job.status = "COMPLETED"
            job.result = {"results": results}
            db.commit()
            
        logger.info(f"Total task time: {time.time() - start_time:.2f}s")
        return {"status": "success", "results": results}
    except Exception as e:
        logger.error(f"Task failed: {str(e)}")
        if job:
            job.status = "FAILED"
            job.error = str(e)
            db.commit()
        raise e
    finally:
        db.close()

def generate_ai_report_task(task_id: str, node_name: str, node_type: str = "Table"):
    db = SessionLocal()
    report_record = db.query(AIReport).filter(AIReport.id == task_id).first()
    
    if not report_record:
        report_record = AIReport(id=task_id, node_name=node_name, node_type=node_type)
        db.add(report_record)
        db.commit()
    
    report_record.status = "PROCESSING"
    db.commit()
    
    try:
        # Run the async generator in a sync context
        report_data = asyncio.run(report_generator.generate_impact_report(node_name, node_type))
        
        report_record.status = "COMPLETED"
        report_record.severity = report_data["severity"]
        report_record.score = report_data["score"]
        report_record.blast_radius = json.dumps(report_data["affected_nodes"])
        report_record.report_markdown = report_data["report_markdown"]
        db.commit()
        
        return {"status": "success", "report_id": str(report_record.id)}
    except Exception as e:
        logger.error(f"AI Report task failed: {str(e)}")
        report_record.status = "FAILED"
        report_record.error = str(e)
        db.commit()
        raise e
    finally:
        db.close()
