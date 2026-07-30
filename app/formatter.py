from app.models import Answer
from app.logger import get_logger

logger = get_logger(__name__)

class ResponseFormatter:
    """
    Formats the final output into a professional, readable CLI display.
    """
    @staticmethod
    def format_console(answer: Answer) -> str:
        logger.info("Formatting final response...")
        
        separator = "=============================================================="
        
        lines = [
            separator,
            "QUESTION",
            separator,
            answer.question,
            "",
            separator,
            "RESEARCH REPORT",
            separator,
            answer.answer,
            "",
        ]
        
        if answer.sources:
            lines.extend([
                separator,
                "SOURCES & CONFIDENCE",
                separator,
                f"Confidence Level: {answer.confidence}",
                f"Reason: {answer.confidence_reason}",
                ""
            ])
            for src in answer.sources:
                lines.append(f"[{src['id']}] {src['source']} (Page {src['page']}) - Relevance: {src['similarity_score']}")
            lines.append("")
            
        if answer.limitations:
            lines.extend([
                separator,
                "LIMITATIONS",
                separator,
                answer.limitations,
                ""
            ])
            
        lines.extend([
            separator,
            "TIMING METRICS",
            separator,
            f"Retrieval: {answer.retrieval_time}s | LLM: {answer.llm_time}s | Total: {answer.total_time}s",
            separator
        ])
        return "\n".join(lines)
