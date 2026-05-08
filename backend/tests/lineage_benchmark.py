import time
from app.parsers.lineage_extractor import LineageExtractor
from app.core.database import SessionLocal
from app.services.schema_registry_service import SchemaRegistryService

TEST_QUERIES = [
    {
        "name": "Nested CTE",
        "sql": "WITH a AS (SELECT * FROM orders), b AS (SELECT * FROM a) SELECT * FROM b",
        "dialect": "postgres"
    },
    {
        "name": "Joins and Aliases",
        "sql": "SELECT o.id, c.name FROM orders o JOIN customers c ON o.customer_id = c.id",
        "dialect": "postgres"
    },
    {
        "name": "Transformations",
        "sql": "SELECT SUM(amount) as total_rev, COUNT(*) as cnt FROM sales",
        "dialect": "postgres"
    },
    {
        "name": "Wildcard (Requires Schema)",
        "sql": "SELECT * FROM products",
        "dialect": "postgres"
    }
]

def run_benchmark():
    db = SessionLocal()
    schema_service = SchemaRegistryService(db)
    extractor = LineageExtractor(schema_service=schema_service)
    
    print("--- LineageIQ Performance & Accuracy Benchmark ---")
    for test in TEST_QUERIES:
        start = time.time()
        try:
            lineage = extractor.extract_lineage(test["sql"])
            duration = time.time() - start
            print(f"PASS: {test['name']} ({duration:.4f}s) - {len(lineage)} dependencies found")
        except Exception as e:
            print(f"FAIL: {test['name']} - Error: {str(e)}")
    
    db.close()

if __name__ == "__main__":
    run_benchmark()
