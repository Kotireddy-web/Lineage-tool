from app.graph.neo4j_service import neo4j_service
from typing import List, Dict, Any

class ImpactEngine:
    @staticmethod
    def analyze_downstream(node_name: str, node_type: str = "Table") -> Dict[str, Any]:
        """
        Find all downstream nodes affected by a change in the given node.
        """
        query = f"""
        MATCH (start:{node_type} {{name: $name}})
        MATCH (start)-[:FEEDS_INTO*1..10]->(affected:Table)
        RETURN DISTINCT affected.name as name, labels(affected) as types
        """
        if node_type == "Column":
            query = """
            MATCH (start:Column {name: $name})
            MATCH (affected:Column)-[:DERIVES_FROM*1..10]->(start)
            RETURN DISTINCT affected.name as name, affected.table_ref as table, labels(affected) as types
            """

        results = neo4j_service.run_query(query, {"name": node_name})
        
        # Calculate severity based on number of affected nodes
        severity = "Low"
        if len(results) > 10: severity = "Critical"
        elif len(results) > 5: severity = "High"
        elif len(results) > 2: severity = "Medium"

        return {
            "node": node_name,
            "affected_count": len(results),
            "severity": severity,
            "affected_nodes": results
        }

    @staticmethod
    def analyze_upstream(node_name: str, node_type: str = "Table") -> List[Dict[str, Any]]:
        """
        Find all upstream sources for a given node.
        """
        query = f"""
        MATCH (start:{node_type} {{name: $name}})
        MATCH (source:Table)-[:FEEDS_INTO*1..10]->(start)
        RETURN DISTINCT source.name as name
        """
        if node_type == "Column":
            query = """
            MATCH (start:Column {name: $name})
            MATCH (start)-[:DERIVES_FROM*1..10]->(source:Column)
            RETURN DISTINCT source.name as name, source.table_ref as table
            """
        return neo4j_service.run_query(query, {"name": node_name})
