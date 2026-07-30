from dataclasses import dataclass
from typing import List, Optional, Dict, Any

@dataclass
class Document:
    """Represents a standardized document (or page) extracted from a file."""
    source: str
    page: int
    text: str
    doc_type: str = "Unknown"
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class Chunk:
    """Represents a chunk of text split from a document, ready for embedding."""
    chunk_id: str
    source: str
    page: int
    chunk_number: int
    text: str
    word_count: int
    doc_type: str = "Unknown"

@dataclass
class RetrievedChunk:
    """Represents a chunk retrieved from the vector store, including similarity score."""
    chunk: Chunk
    similarity_score: float

@dataclass
class Answer:
    """Represents the final structured output from the LLM."""
    question: str
    answer: str
    confidence: str
    confidence_reason: str
    evidence_summary: str
    sources: List[Dict[str, Any]]
    limitations: Optional[str] = None
    retrieval_time: float = 0.0
    llm_time: float = 0.0
    total_time: float = 0.0
