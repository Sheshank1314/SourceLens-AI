from typing import List
from app.models import Document, Chunk
from app.config import CHUNK_SIZE, CHUNK_OVERLAP
from app.logger import get_logger

logger = get_logger(__name__)

class DocumentChunker:
    """
    Splits cleaned documents into overlapping chunks, respecting sentence 
    boundaries where possible to preserve semantic meaning.
    """
    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_documents(self, documents: List[Document]) -> List[Chunk]:
        all_chunks = []
        for doc in documents:
            text_chunks = self._chunk_text(doc.text)
            for i, chunk_text in enumerate(text_chunks):
                all_chunks.append(Chunk(
                    chunk_id=f"{doc.source}_p{doc.page}_c{i}",
                    source=doc.source,
                    page=doc.page,
                    chunk_number=i,
                    text=chunk_text,
                    word_count=len(chunk_text.split()),
                    doc_type=doc.doc_type
                ))
        logger.info(f"Generated {len(all_chunks)} chunks from {len(documents)} document pages.")
        return all_chunks

    def _chunk_text(self, text: str) -> List[str]:
        chunks = []
        start = 0
        text_len = len(text)
        
        if text_len <= self.chunk_size:
            return [text] if text.strip() else []
            
        while start < text_len:
            end = start + self.chunk_size
            
            # If we're not at the end of the text, find a sensible boundary
            if end < text_len:
                # 1. Try to find a paragraph break
                boundary = text.rfind('\n\n', start, end)
                # 2. Try to find a sentence boundary
                if boundary == -1 or boundary <= start + (self.chunk_size // 2):
                    boundary = text.rfind('. ', start, end)
                # 3. Fallback to space
                if boundary == -1 or boundary <= start + (self.chunk_size // 2):
                    boundary = text.rfind(' ', start, end)
                
                if boundary != -1 and boundary > start:
                    end = boundary + 1 # Include the boundary character
            
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(chunk_text)
                
            start = end - self.chunk_overlap
            
            # Prevent infinite loops if overlap is misconfigured
            if start < 0 or end <= start:
                start = end
                
        return chunks
