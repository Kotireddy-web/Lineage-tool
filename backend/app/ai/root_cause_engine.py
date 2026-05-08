from typing import List, Dict, Any
from app.graph.neo4j_service import neo4j_service

class RootCauseEngine:
    @staticmethod
    def trace_origin(node_name: str, node_type: str = "Table") -> Dict[str, Any]:
        """
        Trace the origin (root sources) of a given node.
        """
        query = f"""
        MATCH (n:{node_type} {{name: $name}})
        MATCH p = (source:Table)-[:FEEDS_INTO*1..10]->(n)
        WHERE NOT (source)<-[:FEEDS_INTO]-()
        RETURN source.name as origin, nodes(p) as path
        """
        if node_type == "Column":
            query = """
            MATCH (n:Column {name: $name})
            MATCH p = (n)-[:DERIVES_FROM*1..10]->(source:Column)
            WHERE NOT (source)-[:DERIVES_FROM]->()
            RETURN source.name as origin, source.table_ref as origin_table, nodes(p) as path
            """
            
        results = neo4j_service.run_query(query, {"name": node_name})
        
        origins = []
        paths = []
        for res in results:
            origins.append(res.get("origin"))
            path_nodes = []
            for node in res.get("path", []):
                path_nodes.append({
                    "name": node.get("name"),
                    "type": list(node.labels)[0] if hasattr(node, 'labels') else "Unknown",
                    "table_ref": node.get("table_ref")
                })
            paths.append(path_nodes)

        return {
            "node": node_name,
            "origins": list(set(origins)),
            "lineage_paths": paths
        }

root_cause_engine = RootCauseEngine()
