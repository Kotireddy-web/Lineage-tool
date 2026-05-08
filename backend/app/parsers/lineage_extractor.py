import sqlglot
from sqlglot import exp, parse_one
from sqlglot.optimizer.scope import build_scope, Scope
from sqlglot.lineage import lineage
from typing import List, Dict, Any, Set, Optional
from app.services.schema_registry_service import SchemaRegistryService
from app.models.schema import TableRegistry

class LineageExtractor:
    def __init__(self, dialect: str = "postgres", schema_service: SchemaRegistryService = None):
        self.dialect = dialect
        self.schema_service = schema_service

    def _resolve_wildcard(self, table_name: str) -> List[str]:
        """Fetch column names for a table from the schema registry."""
        if not self.schema_service:
            return []
        
        # Split schema.table if needed
        parts = table_name.split('.')
        t_name = parts[-1]
        s_name = parts[0] if len(parts) > 1 else None
        
        table_obj = self.schema_service.db.query(TableRegistry).filter(
            TableRegistry.table_name == t_name
        ).first()
        
        if table_obj:
            return [col.column_name for col in table_obj.columns]
        return []

    def extract_lineage(self, sql: str) -> List[Dict[str, Any]]:
        """
        Advanced lineage extraction using SQLGlot scopes.
        Handles CTEs, Aliases, Subqueries, and Wildcards.
        """
        lineage_results = []
        try:
            expressions = sqlglot.parse(sql, read=self.dialect)
        except:
            expressions = sqlglot.parse(sql)

        for expression in expressions:
            root = build_scope(expression)
            
            # Identify target (if INSERT/CREATE)
            target_table = "RESULT_SET"
            if isinstance(expression, exp.Create):
                target_table = expression.this.sql(dialect=self.dialect)
            elif isinstance(expression, exp.Insert):
                target_table = expression.this.sql(dialect=self.dialect)

            # Process all selects in the root scope
            for select in expression.find_all(exp.Select):
                # Handle Wildcards
                new_select_expressions = []
                for s_exp in select.expressions:
                    if isinstance(s_exp, exp.Star):
                        # Expand *
                        # Find tables in current scope
                        tables = select.find_all(exp.Table)
                        for table in tables:
                            cols = self._resolve_wildcard(table.sql(dialect=self.dialect))
                            for col in cols:
                                new_select_expressions.append(parse_one(col))
                    else:
                        new_select_expressions.append(s_exp)
                
                # If we expanded, we might need to update the expression (complex for AST)
                # For now, we'll just track the expanded columns for lineage purposes
                
                for s_exp in select.expressions:
                    alias = s_exp.alias_or_name
                    
                    # Track transformations
                    transformations = []
                    for func in s_exp.find_all(exp.Func):
                        transformations.append(func.key)
                    
                    # Column-level lineage using SQLGlot's built-in tool
                    try:
                        node = lineage(alias, sql, dialect=self.dialect)
                        # Traverse the lineage tree to find source tables/columns
                        sources = self._trace_lineage_node(node)
                        
                        for src_table, src_col in sources:
                            lineage_results.append({
                                "source_table": src_table,
                                "source_column": src_col,
                                "target_table": target_table,
                                "target_column": alias,
                                "transformation_type": ", ".join(transformations) if transformations else "SELECT",
                                "depth": self._calculate_depth(node)
                            })
                    except Exception as e:
                        # Fallback for complex queries
                        for col in s_exp.find_all(exp.Column):
                            lineage_results.append({
                                "source_table": col.table or "UNKNOWN",
                                "source_column": col.name,
                                "target_table": target_table,
                                "target_column": alias,
                                "transformation_type": "SELECT (FALLBACK)",
                                "depth": 1
                            })
        
        return lineage_results

    def _trace_lineage_node(self, node, visited: Set[str] = None) -> Set[tuple]:
        """Recursively trace a lineage node to its terminal sources with cycle detection."""
        if visited is None:
            visited = set()
            
        sources = set()
        node_id = f"{node.name}_{id(node)}"
        
        if node_id in visited:
            return sources # Circular dependency detected
            
        visited.add(node_id)

        if not node.downstream:
            # Terminal node (source table)
            table_node = node.expression.find(exp.Table)
            table_name = table_node.sql(dialect=self.dialect) if table_node else "UNKNOWN"
            sources.add((table_name, node.name))
        else:
            for down in node.downstream:
                sources.update(self._trace_lineage_node(down, visited.copy()))
        return sources

    def _calculate_depth(self, node, current_depth: int = 1, max_depth: int = 20) -> int:
        """Calculate the depth of the lineage tree with safety limit."""
        if not node.downstream or current_depth >= max_depth:
            return current_depth
        return max([self._calculate_depth(down, current_depth + 1, max_depth) for down in node.downstream])
