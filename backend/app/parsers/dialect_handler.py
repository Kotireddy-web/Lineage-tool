from typing import Optional

class DialectHandler:
    SUPPORTED_DIALECTS = {
        "postgres", "mysql", "snowflake", "bigquery", "redshift", "duckdb", "sqlite", "oracle", "tsql"
    }

    @staticmethod
    def validate_dialect(dialect: Optional[str]) -> str:
        if not dialect:
            return "postgres" # Default
        
        d = dialect.lower()
        if d in DialectHandler.SUPPORTED_DIALECTS:
            return d
        
        # Map common names
        mapping = {
            "postgresql": "postgres",
            "sqlserver": "tsql",
            "mssql": "tsql",
            "google": "bigquery",
            "aws": "redshift"
        }
        return mapping.get(d, "postgres")
