from typing import List, Dict, Any
from app.models import RetrievedChunk
from app.retriever import SemanticRetriever
from app.logger import get_logger

logger = get_logger(__name__)

class ResearchEngine:
    """
    The intelligence layer that coordinates retrieval, analyzes evidence,
    removes exact duplicates, and builds the structured context for the LLM.
    """
    def __init__(self, retriever: SemanticRetriever):
        self.retriever = retriever

    def conduct_research(self, query: str, top_k: int = 5, doc_type_filter: str = "All Documents") -> Dict[str, Any]:
        """
        Executes the research process and returns a payload containing 
        the formatted context and the raw retrieved chunks for citations.
        """
        logger.info("Research Engine starting investigation...")
        retrieved = self.retriever.retrieve(query, top_k=top_k, doc_type_filter=doc_type_filter)
        
        if not retrieved:
            logger.warning("No evidence retrieved. The Vector Store may be empty.")
            return {"context_string": "No relevant context found.", "raw_chunks": []}
            
        # 1. Analyze and filter evidence (e.g., duplicate removal)
        unique_chunks = self._deduplicate(retrieved)
        
        # 2. Sort by similarity to ensure the best context is at the top
        unique_chunks.sort(key=lambda x: x.similarity_score, reverse=True)
        
        # 3. Build the structured context string for the prompt
        context_string = self._build_context(unique_chunks)
        
        logger.info(f"Research Engine compiled context from {len(unique_chunks)} unique sources.")
        return {
            "context_string": context_string,
            "raw_chunks": unique_chunks
        }

    def _deduplicate(self, chunks: List[RetrievedChunk]) -> List[RetrievedChunk]:
        seen_texts = set()
        source_counts = {}
        unique = []
        
        for rc in chunks:
            source = rc.chunk.source
            source_counts.setdefault(source, 0)
            
            # Skip if we already have 2 chunks from this specific source (diversity constraint)
            if source_counts[source] >= 2:
                logger.info(f"Research Engine skipped chunk from {source} (Max 2 per source reached)")
                continue
                
            # A simple hash based on the text to catch exact duplicates
            # caused by chunk overlap or identical passages
            if rc.chunk.text not in seen_texts:
                seen_texts.add(rc.chunk.text)
                source_counts[source] += 1
                unique.append(rc)
            else:
                logger.info(f"Research Engine removed duplicate chunk from {source}")
                
        return unique

    def _build_context(self, chunks: List[RetrievedChunk]) -> str:
        """
        Formats the chunks into a clean, readable string for the LLM prompt.
        """
        sections = []
        for i, rc in enumerate(chunks, 1):
            header = f"--- Source {i}: {rc.chunk.source} (Page {rc.chunk.page}) ---"
            sections.append(f"{header}\n{rc.chunk.text}\n")
            
        return "\n".join(sections)
