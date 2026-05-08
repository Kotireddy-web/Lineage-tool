from typing import List, Dict, Any

class RecommendationEngine:
    @staticmethod
    def get_recommendations(node_name: str, severity: str, impact_count: int) -> List[str]:
        """
        Generate list of recommendations based on analysis results.
        """
        recs = []
        
        if severity == "Critical":
            recs.append("🔴 Halt deployment: Critical downstream systems are impacted.")
            recs.append("Notify analytics and business stakeholders immediately.")
            recs.append("Perform a full impact validation on the 'Revenue' and 'Executive' dashboards.")
        elif severity == "High":
            recs.append("🟠 Review downstream models for potential schema breakages.")
            recs.append("Coordinate with the Data Engineering team before applying changes.")
        elif severity == "Medium":
            recs.append("🟡 Update downstream documentation to reflect the changes.")
            recs.append("Monitor ETL jobs for the next 24 hours after deployment.")
        else:
            recs.append("🟢 Low impact: Standard deployment procedure recommended.")

        if impact_count > 5:
            recs.append(f"Automation check: {impact_count} downstream nodes require SQL verification.")
        
        recs.append("Recommended: Generate a full AI Impact Report for auditing.")
        
        return recs

recommendation_engine = RecommendationEngine()
