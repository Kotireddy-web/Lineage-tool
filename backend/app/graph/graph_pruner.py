from typing import List, Dict, Any

class GraphPruner:
    @staticmethod
    def prune_affected_nodes(nodes: List[Dict[str, Any]], max_nodes: int = 50) -> List[Dict[str, Any]]:
        """
        Prune the list of affected nodes to stay within token limits.
        Prioritizes by node importance (labels, depth).
        """
        if len(nodes) <= max_nodes:
            return nodes
            
        # Prioritize Tables over Columns
        sorted_nodes = sorted(nodes, key=lambda x: ("Table" in x.get("types", []), x.get("depth", 0)), reverse=True)
        
        pruned = sorted_nodes[:max_nodes]
        return pruned

    @staticmethod
    def summarize_path(path: List[Dict[str, Any]]) -> str:
        """
        Convert a long lineage path into a summarized string.
        """
        if len(path) <= 5:
            return " -> ".join([n['name'] for n in path])
            
        return f"{path[0]['name']} -> ... ({len(path)-2} intermediate) -> {path[-1]['name']}"

graph_pruner = GraphPruner()
