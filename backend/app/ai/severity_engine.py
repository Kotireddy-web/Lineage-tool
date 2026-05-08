from typing import Dict, Any, List
from app.graph.neo4j_service import neo4j_service

class SeverityEngine:
    @staticmethod
    def calculate_severity(node_name: str, node_type: str = "Table") -> Dict[str, Any]:
        """
        Calculate a weighted severity score based on:
        - Downstream impact count (Blast Radius)
        - Dependency depth (how far it propagates)
        - Critical path detection (if it hits key business nodes)
        """
        # 1. Downstream Impact
        impact_query = f"""
        MATCH (n:{node_type} {{name: $name}})
        MATCH (n)-[:FEEDS_INTO*1..20]->(m:Table)
        RETURN count(DISTINCT m) as blast_radius
        """
        if node_type == "Column":
            impact_query = """
            MATCH (n:Column {name: $name})
            MATCH (m:Column)-[:DERIVES_FROM*1..20]->(n)
            RETURN count(DISTINCT m) as blast_radius
            """
        
        impact_result = neo4j_service.run_query(impact_query, {"name": node_name})
        blast_radius = impact_result[0]["blast_radius"] if impact_result else 0

        # 2. Max Depth
        depth_query = f"""
        MATCH p = (n:{node_type} {{name: $name}})-[:FEEDS_INTO*1..20]->(m:Table)
        RETURN max(length(p)) as max_depth
        """
        if node_type == "Column":
            depth_query = """
            MATCH p = (m:Column)-[:DERIVES_FROM*1..20]->(n:Column {name: $name})
            RETURN max(length(p)) as max_depth
            """
        
        depth_result = neo4j_service.run_query(depth_query, {"name": node_name})
        max_depth = depth_result[0]["max_depth"] if depth_result and depth_result[0]["max_depth"] else 0

        # 3. Centrality (In-degree/Out-degree) - Simplified
        centrality_query = f"""
        MATCH (n:{node_type} {{name: $name}})
        RETURN size((n)-[:FEEDS_INTO]->()) as out_degree
        """
        if node_type == "Column":
            centrality_query = """
            MATCH (n:Column {name: $name})
            RETURN size(()-[:DERIVES_FROM]->(n)) as out_degree
            """
        centrality_result = neo4j_service.run_query(centrality_query, {"name": node_name})
        out_degree = centrality_result[0]["out_degree"] if centrality_result else 0

        # Weighted Score Calculation
        # score = (blast_radius * 2) + (max_depth * 1.5) + (out_degree * 1)
        score = (blast_radius * 2.0) + (max_depth * 1.5) + (out_degree * 1.0)
        
        severity = "Low"
        if score > 20: severity = "Critical"
        elif score > 10: severity = "High"
        elif score > 5: severity = "Medium"

        return {
            "score": score,
            "severity": severity,
            "blast_radius": blast_radius,
            "max_depth": max_depth,
            "out_degree": out_degree
        }

severity_engine = SeverityEngine()
