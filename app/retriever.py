from typing import List
from app.models import RetrievedChunk
from app.embeddings import EmbeddingGenerator
from app.vector_store import VectorStore
from app.logger import get_logger

logger = get_logger(__name__)

class SemanticRetriever:
    """
    Connects the embedding generator and vector store to retrieve
    the most relevant chunks for a given user question.
    """
    def __init__(self, embedder: EmbeddingGenerator, vector_store: VectorStore):
        self.embedder = embedder
        self.vector_store = vector_store

    def retrieve(self, query: str, top_k: int = 5, doc_type_filter: str = "All Documents") -> List[RetrievedChunk]:
        logger.info(f"Retrieving top {top_k} chunks for query: '{query}' (Filter: {doc_type_filter})")
        
        # 1. Embed the query
        query_embedding = self.embedder.generate_query(query)
        
        # 2. Search FAISS + BM25
        raw_results = self.vector_store.search(query, query_embedding, top_k=top_k, doc_type_filter=doc_type_filter)
        
        # 3. Convert to typed objects
        retrieved_chunks = []
        for chunk, score in raw_results:
            retrieved_chunks.append(RetrievedChunk(chunk=chunk, similarity_score=score))
            
        logger.info(f"Successfully retrieved {len(retrieved_chunks)} chunks.")
        return retrieved_chunks
