import os
import datetime
from app.models import Answer
from app.formatter import ResponseFormatter
from app.logger import get_logger

logger = get_logger(__name__)

class ReportExporter:
    @staticmethod
    def export_markdown(answer: Answer) -> str:
        """Exports the formatted answer to a markdown file in the outputs directory."""
        os.makedirs("outputs", exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"outputs/research_report_{timestamp}.md"
        
        content = ResponseFormatter.format_console(answer)
        
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"Report exported to {filename}")
            return filename
        except Exception as e:
            logger.error(f"Failed to export report: {e}")
            return ""
