import sqlglot
from sqlglot import exp, parse_one
from typing import List, Dict, Any, Optional

class SQLParser:
    def __init__(self, dialect: str = "postgres"):
        self.dialect = dialect

    def parse_query(self, sql: str) -> List[exp.Expression]:
        """Parse SQL into a list of sqlglot expressions."""
        try:
            return sqlglot.parse(sql, read=self.dialect)
        except Exception as e:
            # Fallback to general if dialect fails
            try:
                return sqlglot.parse(sql)
            except:
                raise ValueError(f"Failed to parse SQL: {str(e)}")

    def get_tables(self, expression: exp.Expression) -> List[str]:
        """Extract all table names from an expression."""
        tables = []
        for table in expression.find_all(exp.Table):
            tables.append(table.sql(dialect=self.dialect))
        return list(set(tables))

    def get_ast_json(self, expression: exp.Expression) -> Dict[str, Any]:
        """Return a simplified AST as a dictionary (placeholder for now)."""
        return {"type": expression.key, "sql": expression.sql()}
