from typing import Dict, Any, List
from app.graph.neo4j_service import neo4j_service

class LineageExplainer:
    @staticmethod
    def explain_flow(node_name: str, node_type: str = "Table") -> str:
        """
        Generates a basic text explanation of where the data comes from and goes.
        This is used as context for the AI or as a standalone lightweight explanation.
        """
        # Get Upstream
        u_query = f"""
        MATCH (n:{node_type} {{name: $name}})
        MATCH (source:Table)-[:FEEDS_INTO]->(n)
        RETURN source.name as name
        """
        if node_type == "Column":
            u_query = """
            MATCH (n:Column {name: $name})
            MATCH (n)-[:DERIVES_FROM]->(source:Column)
            RETURN source.name as name, source.table_ref as table
            """
        
        upstreams = neo4j_service.run_query(u_query, {"name": node_name})
        
        # Get Downstream
        d_query = f"""
        MATCH (n:{node_type} {{name: $name}})
        MATCH (n)-[:FEEDS_INTO]->(target:Table)
        RETURN target.name as name
        """
        if node_type == "Column":
            d_query = """
            MATCH (n:Column {name: $name})
            MATCH (target:Column)-[:DERIVES_FROM]->(n)
            RETURN target.name as name, target.table_ref as table
            """
            
        downstreams = neo4j_service.run_query(d_query, {"name": node_name})

        # Build Explanation
        if node_type == "Table":
            sources = ", ".join([u['name'] for u in upstreams]) if upstreams else "direct source"
            targets = ", ".join([d['name'] for d in downstreams]) if downstreams else "no direct downstream tables"
            explanation = f"Table '{node_name}' is fed by {sources} and provides data to {targets}."
        else:
            sources = ", ".join([f"{u['table']}.{u['name']}" for u in upstreams]) if upstreams else "source input"
            targets = ", ".join([f"{d['table']}.{d['name']}" for d in downstreams]) if downstreams else "no downstream columns"
            explanation = f"Column '{node_name}' derives from {sources} and impacts {targets}."

        return explanation

lineage_explainer = LineageExplainer()
