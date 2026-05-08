import re
from fastapi import HTTPException

class SQLValidator:
    @staticmethod
    def validate_sql(sql: str):
        """Basic sanitization and validation."""
        if not sql or len(sql.strip()) < 5:
            raise HTTPException(status_code=400, detail="SQL query too short")
        
        # Check for obvious malicious patterns (very basic)
        blocked = ["DROP TABLE", "TRUNCATE", "DELETE FROM"]
        for b in blocked:
            if b in sql.upper():
                raise HTTPException(status_code=400, detail=f"Blocked SQL keyword: {b}")
        
        return sql

    @staticmethod
    def validate_file_extension(filename: str):
        if not filename.endswith('.sql') and not filename.endswith('.ddl'):
             raise HTTPException(status_code=400, detail="Invalid file extension. Use .sql or .ddl")
