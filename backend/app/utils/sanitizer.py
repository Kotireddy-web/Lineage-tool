import re
from typing import List, Dict, Any

class Sanitizer:
    @staticmethod
    def sanitize_sql(sql: str) -> str:
        """
        Remove sensitive comments and escape potential prompt injection attempts in SQL.
        """
        if not sql:
            return ""
            
        # 1. Remove multi-line comments that might contain hidden instructions
        sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
        
        # 2. Remove single-line comments
        sql = re.sub(r'--.*$', '', sql, flags=re.MULTILINE)
        
        # 3. Escape potential prompt injection keywords if they appear in suspicious contexts
        # (Very basic check, can be expanded)
        dangerous_patterns = [
            r"ignore all previous instructions",
            r"system prompt",
            r"you are now",
            r"forget everything"
        ]
        
        for pattern in dangerous_patterns:
            sql = re.sub(pattern, "[REDACTED]", sql, flags=re.IGNORECASE)
            
        return sql.strip()

    @staticmethod
    def sanitize_metadata(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize metadata dictionary before sending to AI.
        """
        sanitized = {}
        for key, value in data.items():
            if isinstance(value, str):
                sanitized[key] = Sanitizer.sanitize_sql(value)
            elif isinstance(value, list):
                sanitized[key] = [Sanitizer.sanitize_sql(v) if isinstance(v, str) else v for v in value]
            elif isinstance(value, dict):
                sanitized[key] = Sanitizer.sanitize_metadata(value)
            else:
                sanitized[key] = value
        return sanitized

sanitizer = Sanitizer()
