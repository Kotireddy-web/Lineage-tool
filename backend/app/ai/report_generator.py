import anthropic
from typing import Dict, Any, List
from app.core.config import settings
from app.ai.severity_engine import severity_engine
from app.ai.root_cause_engine import root_cause_engine
from app.ai.recommendation_engine import recommendation_engine
from app.ai.lineage_explainer import lineage_explainer
from app.ai.prompt_builder import prompt_builder
from app.graph.impact_engine import ImpactEngine
from app.utils.cache import cache_service
from app.utils.sanitizer import sanitizer

class ReportGenerator:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY) if settings.ANTHROPIC_API_KEY else None

    async def generate_impact_report(self, node_name: str, node_type: str = "Table") -> Dict[str, Any]:
        """
        Orchestrate the full AI impact report generation.
        """
        cache_key = f"ai_report:{node_type}:{node_name}"
        cached_report = cache_service.get(cache_key)
        if cached_report:
            return cached_report

        # 1. Gather Graph Intelligence
        s_node_name = sanitizer.sanitize_sql(node_name)
        severity_data = sanitizer.sanitize_metadata(severity_engine.calculate_severity(s_node_name, node_type))
        downstream_impact = sanitizer.sanitize_metadata(ImpactEngine.analyze_downstream(s_node_name, node_type))
        origin_data = sanitizer.sanitize_metadata(root_cause_engine.trace_origin(s_node_name, node_type))
        explanation = sanitizer.sanitize_sql(lineage_explainer.explain_flow(s_node_name, node_type))
        recommendations = [sanitizer.sanitize_sql(r) for r in recommendation_engine.get_recommendations(
            s_node_name, 
            severity_data["severity"], 
            severity_data["blast_radius"]
        )]

        # 2. Build AI Prompt
        prompt = prompt_builder.build_impact_report_prompt(
            s_node_name,
            severity_data,
            downstream_impact["affected_nodes"],
            origin_data["origins"],
            explanation
        )

        # 3. Call Claude AI (if API key is available)
        report_content = "AI Report could not be generated: ANTHROPIC_API_KEY is missing."
        usage_record = None
        
        if self.client:
            import time
            from app.core.database import SessionLocal
            from app.models.usage import AIUsage
            
            start_time = time.time()
            try:
                message = self.client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=2000,
                    temperature=0,
                    system="You are a data lineage expert assistant.",
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                report_content = message.content[0].text
                latency = int((time.time() - start_time) * 1000)
                
                # Track usage
                db = SessionLocal()
                usage_record = AIUsage(
                    task_type="impact_report",
                    node_name=s_node_name,
                    model_name="claude-3-sonnet",
                    prompt_tokens=message.usage.input_tokens,
                    completion_tokens=message.usage.output_tokens,
                    total_tokens=message.usage.input_tokens + message.usage.output_tokens,
                    latency_ms=latency,
                    status="SUCCESS"
                )
                usage_record.calculate_cost()
                db.add(usage_record)
                db.commit()
                db.close()
                
            except Exception as e:
                latency = int((time.time() - start_time) * 1000)
                report_content = f"Error generating AI report: {str(e)}"
                db = SessionLocal()
                usage_record = AIUsage(
                    task_type="impact_report",
                    node_name=s_node_name,
                    model_name="claude-3-sonnet",
                    status="FAILED",
                    latency_ms=latency
                )
                db.add(usage_record)
                db.commit()
                db.close()

        report_result = {
            "node": node_name,
            "type": node_type,
            "severity": severity_data["severity"],
            "score": severity_data["score"],
            "blast_radius": severity_data["blast_radius"],
            "report_markdown": report_content,
            "recommendations": recommendations,
            "affected_nodes": downstream_impact["affected_nodes"],
            "origins": origin_data["origins"]
        }
        cache_service.set(cache_key, report_result)
        return report_result

report_generator = ReportGenerator()
