from app.graph.neo4j_service import neo4j_service
from typing import List, Dict, Any

class GraphBuilder:
    @staticmethod
    def build_from_lineage(lineage_data: List[Dict[str, Any]]):
        """
        Batch process lineage metadata into Neo4j for high performance.
        """
        if not lineage_data: return

        # 1. Prepare Batch Data
        tables = set()
        columns = [] # List of {table, col}
        feeds = []   # List of {src, tgt}
        derives = [] # List of {src_t, src_c, tgt_t, tgt_c, trans}

        for entry in lineage_data:
            st, sc = entry.get("source_table"), entry.get("source_column")
            tt, tc = entry.get("target_table"), entry.get("target_column")
            trans = entry.get("transformation_type")

            if st and st != "UNKNOWN": tables.add(st)
            if tt and tt != "UNKNOWN": tables.add(tt)
            
            if st and sc: columns.append({"t": st, "c": sc})
            if tt and tc: columns.append({"t": tt, "c": tc})
            
            if st and tt and st != tt: feeds.append({"s": st, "t": tt})
            if all([st, sc, tt, tc]): derives.append({"st": st, "sc": sc, "tt": tt, "tc": tc, "tr": trans})

        # 2. Execute Batch Queries
        # Tables
        neo4j_service.execute_write(
            "UNWIND $batch as name MERGE (t:Table {name: name}) ON CREATE SET t.created_at = timestamp()",
            {"batch": list(tables)}
        )
        
        # Columns & Table Links
        neo4j_service.execute_write(
            "UNWIND $batch as item MATCH (t:Table {name: item.t}) MERGE (c:Column {name: item.c, table_ref: item.t}) MERGE (t)-[:HAS_COLUMN]->(c)",
            {"batch": columns}
        )

        # Feeds Into (Table Level)
        neo4j_service.execute_write(
            "UNWIND $batch as item MATCH (s:Table {name: item.s}) MATCH (t:Table {name: item.t}) MERGE (s)-[:FEEDS_INTO]->(t)",
            {"batch": feeds}
        )

        # Derives From (Column Level)
        neo4j_service.execute_write(
            "UNWIND $batch as item MATCH (sc:Column {name: item.sc, table_ref: item.st}) MATCH (tc:Column {name: item.tc, table_ref: item.tt}) MERGE (tc)-[r:DERIVES_FROM]->(sc) SET r.transformation = item.tr",
            {"batch": derives}
        )

    @staticmethod
    def _create_table_node(table_name: str):
        if not table_name or table_name == "UNKNOWN": return
        query = """
        MERGE (t:Table {name: $name})
        ON CREATE SET t.created_at = timestamp()
        """
        neo4j_service.execute_write(query, {"name": table_name})

    @staticmethod
    def _create_column_node(table_name: str, column_name: str):
        if not table_name or not column_name: return
        query = """
        MATCH (t:Table {name: $table_name})
        MERGE (c:Column {name: $column_name, table_ref: $table_name})
        MERGE (t)-[:HAS_COLUMN]->(c)
        """
        neo4j_service.execute_write(query, {"table_name": table_name, "column_name": column_name})

    @staticmethod
    def _create_derives_relationship(src_t: str, src_c: str, tgt_t: str, tgt_c: str, trans: str):
        if not all([src_t, src_c, tgt_t, tgt_c]): return
        query = """
        MATCH (sc:Column {name: $src_c, table_ref: $src_t})
        MATCH (tc:Column {name: $tgt_c, table_ref: $tgt_t})
        MERGE (tc)-[r:DERIVES_FROM]->(sc)
        SET r.transformation = $trans
        """
        neo4j_service.execute_write(query, {
            "src_c": src_c, "src_t": src_t,
            "tgt_c": tgt_c, "tgt_t": tgt_t,
            "trans": trans
        })

    @staticmethod
    def _create_feeds_relationship(src_t: str, tgt_t: str):
        if not src_t or not tgt_t or src_t == tgt_t: return
        query = """
        MATCH (st:Table {name: $src_t})
        MATCH (tt:Table {name: $tgt_t})
        MERGE (st)-[:FEEDS_INTO]->(tt)
        """
        neo4j_service.execute_write(query, {"src_t": src_t, "tgt_t": tgt_t})
