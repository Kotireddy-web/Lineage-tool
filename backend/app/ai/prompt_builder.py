from typing import List, Dict, Any
from app.graph.graph_pruner import graph_pruner

class PromptBuilder:
    @staticmethod
    def build_impact_report_prompt(
        node_name: str,
        severity_data: Dict[str, Any],
        affected_nodes: List[Dict[str, Any]],
        origins: List[str],
        explanation: str
    ) -> str:
        """
        Construct a detailed prompt for Claude to generate an impact report.
        """
        pruned_nodes = graph_pruner.prune_affected_nodes(affected_nodes, max_nodes=30)
        affected_list = "\n".join([f"- {n['name']} ({', '.join(n['types']) if 'types' in n else 'Node'})" for n in pruned_nodes])
        
        if len(affected_nodes) > len(pruned_nodes):
            affected_list += f"\n- ... and {len(affected_nodes) - len(pruned_nodes)} more nodes (truncated for brevity)."

        prompt = f"""
You are the LineageIQ AI Assistant, an expert in data lineage and impact analysis.
Your task is to generate a professional, human-readable Impact Report for a requested change in the data ecosystem.

### Target Node: {node_name}

### Analysis Context:
- **Severity Score**: {severity_data['score']}
- **Severity Level**: {severity_data['severity']}
- **Blast Radius**: {severity_data['blast_radius']} affected systems
- **Max Dependency Depth**: {severity_data['max_depth']}
- **Lineage Explanation**: {explanation}
- **Data Origins (Sources)**: {", ".join(origins) if origins else "Unknown"}

### Affected Downstream Systems:
{affected_list}

### Requirements for the Report:
1. **Executive Summary**: A high-level overview of the impact.
2. **Technical Details**: Explain the dependency chain and how the change propagates.
3. **Critical Paths**: Identify if any business-critical systems (like dashboards or financial reports) are in the path.
4. **Risk Assessment**: Explain WHY the severity is rated as {severity_data['severity']}.
5. **Recommended Actions**: Provide 3-5 specific, actionable steps to mitigate risks.

Write the report in Markdown format. Use clear headings, bullet points, and bold text for emphasis.
Tone: Professional, authoritative, and helpful.
        """
        return prompt

prompt_builder = PromptBuilder()
