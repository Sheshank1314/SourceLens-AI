from typing import List, Dict, Any
from app.models import RetrievedChunk
from app.logger import get_logger

logger = get_logger(__name__)

class CitationEngine:
    """
    Generates structured citations based on the retrieved evidence.
    """
    @staticmethod
    def generate_citations(retrieved_chunks: List[RetrievedChunk]) -> List[Dict[str, Any]]:
        logger.info("Generating citations for retrieved evidence...")
        citations = []
        for i, rc in enumerate(retrieved_chunks, 1):
            citations.append({
                "id": i,
                "source": rc.chunk.source,
                "page": rc.chunk.page,
                "similarity_score": round(rc.similarity_score, 3)
            })
        return citations
