import uuid
from sqlalchemy import Column, String, DateTime, Integer, Float, Text
from datetime import datetime
from app.core.database import Base, GUID

class AIUsage(Base):
    __tablename__ = "ai_usage"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    task_type = Column(String(100)) # impact_report, root_cause, etc.
    node_name = Column(String(255))
    model_name = Column(String(100))
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    latency_ms = Column(Integer, default=0)
    status = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    def calculate_cost(self):
        """
        Claude 3 Sonnet pricing (example):
        $3.00 / 1M input tokens
        $15.00 / 1M output tokens
        """
        input_cost = (self.prompt_tokens / 1_000_000) * 3.00
        output_cost = (self.completion_tokens / 1_000_000) * 15.00
        self.estimated_cost = input_cost + output_cost
