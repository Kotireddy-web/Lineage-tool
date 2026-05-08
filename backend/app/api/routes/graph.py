from fastapi import APIRouter, Depends
from app.graph.neo4j_service import neo4j_service
from typing import List, Dict, Any

router = APIRouter()

@router.get("/full")
async def get_full_graph():
    """
    Fetch the entire graph in React Flow format.
    """
    node_query = "MATCH (n) RETURN id(n) as id, labels(n) as labels, properties(n) as props"
    edge_query = "MATCH (s)-[r]->(t) RETURN id(s) as source, id(t) as target, type(r) as type"

    try:
        nodes_raw = neo4j_service.run_query(node_query)
        edges_raw = neo4j_service.run_query(edge_query)
    except Exception as e:
        print(f"Neo4j query failed: {str(e)}")
        return {"nodes": [], "edges": []}

    nodes = []
    for n in nodes_raw:
        label = n['labels'][0]
        name = n['props'].get('name', 'Unknown')
        nodes.append({
            "id": str(n['id']),
            "type": label.lower(),
            "data": { "label": name, **n['props'] },
            "position": { "x": 0, "y": 0 } # Frontend will layout
        })

    edges = []
    for e in edges_raw:
        edges.append({
            "id": f"e{e['source']}-{e['target']}",
            "source": str(e['source']),
            "target": str(e['target']),
            "label": e['type'],
            "animated": e['type'] == 'FEEDS_INTO'
        })

    return {"nodes": nodes, "edges": edges}
