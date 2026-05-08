from sqlalchemy.orm import Session
from app.parsers.sql_parser import SQLParser
from app.parsers.lineage_extractor import LineageExtractor
from app.services.schema_registry_service import SchemaRegistryService
from app.services.dependency_service import DependencyService
from app.models.parsed_sql import ParsedQuery
from sqlglot import exp
import uuid

class ParserService:
    def __init__(self, db: Session, dialect: str = "postgres"):
        self.db = db
        self.dialect = dialect
        self.parser = SQLParser(dialect=dialect)
        self.schema_service = SchemaRegistryService(db)
        self.extractor = LineageExtractor(dialect=dialect, schema_service=self.schema_service)
        self.dep_service = DependencyService(db)

    def parse_and_extract(self, sql: str, upload_id: uuid.UUID = None):
        # 1. Parse SQL
        expressions = self.parser.parse_query(sql)
        
        all_results = []

        for expression in expressions:
            # 2. If it's a DDL (Create Table), register it
            if isinstance(expression, exp.Create) and expression.args.get("kind") == "TABLE":
                table_name = expression.this.sql(dialect=self.dialect)
                table_obj = self.schema_service.register_table(table_name)
                
                # Extract columns if present
                schema = expression.this.find(exp.Schema)
                if schema:
                    for column_def in schema.expressions:
                        col_name = column_def.this.sql(dialect=self.dialect)
                        self.schema_service.register_column(table_obj.id, col_name)

            # 3. Extract Advanced Lineage (CTEs, Aliases, Subqueries, Transformations)
            lineage_data = self.extractor.extract_lineage(expression.sql())
            self.dep_service.store_dependencies(lineage_data)
            
            # 4. Sync to Neo4j Graph
            import time
            graph_start = time.time()
            from app.graph.graph_builder import GraphBuilder
            GraphBuilder.build_from_lineage(lineage_data)
            from app.worker import logger
            logger.info(f"Neo4j graph building took {time.time() - graph_start:.2f}s for {len(lineage_data)} entries")
            
            all_results.append({
                "sql": expression.sql(),
                "tables": self.parser.get_tables(expression),
                "lineage_count": len(lineage_data)
            })

        # 4. Store Parsed Query
        if upload_id:
            from app.models.parsed_sql import ParsedQuery
            parsed_q = ParsedQuery(
                upload_id=upload_id,
                raw_sql=sql,
                parsed_json={"results": all_results}
            )
            self.db.add(parsed_q)
            self.db.commit()

        return all_results
