import os
from typing import Dict, Any
from markdown import markdown
from xhtml2pdf import pisa
from datetime import datetime

class ExportService:
    @staticmethod
    def export_to_markdown(report_data: Dict[str, Any]) -> str:
        """
        Create a full markdown file from report data.
        """
        content = f"# LineageIQ Impact Report\n\n"
        content += f"**Generated At**: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC\n"
        content += f"**Target Node**: {report_data['node']} ({report_data['type']})\n"
        content += f"**Severity**: {report_data['severity']} (Score: {report_data['score']})\n"
        content += f"**Blast Radius**: {report_data['blast_radius']} nodes\n\n"
        content += "---\n\n"
        content += report_data['report_markdown']
        content += "\n\n---\n"
        content += "## Actionable Recommendations\n"
        for rec in report_data.get('recommendations', []):
            content += f"- {rec}\n"
        
        return content

    @staticmethod
    def export_to_pdf(report_data: Dict[str, Any], output_path: str) -> bool:
        """
        Convert report to PDF.
        """
        md_content = ExportService.export_to_markdown(report_data)
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                h1 {{ color: #1a365d; border-bottom: 2px solid #1a365d; }}
                h2 {{ color: #2c5282; margin-top: 20px; }}
                .severity {{ font-weight: bold; padding: 5px; border-radius: 4px; }}
                .Critical {{ color: #c53030; background: #fff5f5; }}
                .High {{ color: #c05621; background: #fffaf0; }}
                .Medium {{ color: #b7791f; background: #fffff0; }}
                .Low {{ color: #2f855a; background: #f0fff4; }}
            </style>
        </head>
        <body>
            {markdown(md_content)}
        </body>
        </html>
        """
        
        try:
            with open(output_path, "w+b") as result_file:
                pisa_status = pisa.CreatePDF(html_content, dest=result_file)
                return not pisa_status.err
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return False

export_service = ExportService()
