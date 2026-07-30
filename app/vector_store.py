import faiss
import numpy as np
import pickle
from pathlib import Path
from typing import List, Tuple, Optional
from rank_bm25 import BM25Okapi

from app.models import Chunk
from app.config import VECTOR_STORE_DIR
from app.logger import get_logger

logger = get_logger(__name__)

class VectorStore:
    """
    Manages the FAISS index for semantic search and BM25 index for lexical search,
    performing hybrid retrieval and metadata filtering.
    """
    def __init__(self, index_name: str = "sourcelens"):
        self.index_path = Path(VECTOR_STORE_DIR) / f"{index_name}.index"
        self.meta_path = Path(VECTOR_STORE_DIR) / f"{index_name}_meta.pkl"
        self.index = None
        self.bm25 = None
        self.chunks: List[Chunk] = []

    def build_index(self, embeddings: np.ndarray, chunks: List[Chunk]):
        if len(embeddings) == 0:
            logger.warning("No embeddings provided to build index.")
            return

        dimension = embeddings.shape[1]
        
        # Build FAISS (Semantic)
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        
        # Build BM25 (Lexical)
        tokenized_corpus = [chunk.text.lower().split() for chunk in chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)
        
        self.chunks = chunks
        
        logger.info(f"FAISS and BM25 hybrid indices built with {self.index.ntotal} vectors.")

    def save(self):
        if self.index is None or self.bm25 is None:
            logger.error("Cannot save empty indices.")
            return
            
        faiss.write_index(self.index, str(self.index_path))
        with open(self.meta_path, "wb") as f:
            pickle.dump((self.chunks, self.bm25), f)
        logger.info(f"Saved Hybrid indices and metadata to {VECTOR_STORE_DIR}")

    def load(self) -> bool:
        if not self.index_path.exists() or not self.meta_path.exists():
            logger.warning("No saved Hybrid index found. A new one must be built.")
            return False
            
        self.index = faiss.read_index(str(self.index_path))
        with open(self.meta_path, "rb") as f:
            data = pickle.load(f)
            if isinstance(data, tuple):
                self.chunks, self.bm25 = data
            else:
                # Backwards compatibility
                self.chunks = data
                tokenized_corpus = [chunk.text.lower().split() for chunk in self.chunks]
                self.bm25 = BM25Okapi(tokenized_corpus)
            
        logger.info(f"Loaded Hybrid index with {self.index.ntotal} vectors.")
        return True

    def search(self, query_text: str, query_embedding: np.ndarray, top_k: int = 5, doc_type_filter: str = "All Documents") -> List[Tuple[Chunk, float]]:
        if self.index is None or self.bm25 is None:
            logger.error("Indices not loaded or built. Cannot search.")
            return []
            
        # We fetch more than top_k to account for filtering
        fetch_k = min(len(self.chunks), top_k * 5)
        
        # 1. FAISS Semantic Search
        distances, indices = self.index.search(query_embedding, fetch_k)
        
        faiss_scores = {}
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.chunks):
                # Convert L2 distance to normalized score [0,1]
                distance = distances[0][i]
                sim_score = 1.0 / (1.0 + distance)
                faiss_scores[idx] = float(sim_score)
                
        # Normalize FAISS scores relative to max
        max_faiss = max(faiss_scores.values()) if faiss_scores else 1.0
        faiss_scores = {k: v / max_faiss for k, v in faiss_scores.items()}
                
        # 2. BM25 Lexical Search
        tokenized_query = query_text.lower().split()
        bm25_raw_scores = self.bm25.get_scores(tokenized_query)
        
        # Normalize BM25 scores
        max_bm25 = max(bm25_raw_scores) if max(bm25_raw_scores) > 0 else 1.0
        bm25_scores = {idx: float(score / max_bm25) for idx, score in enumerate(bm25_raw_scores)}
        
        # 3. Weighted Fusion (60% Semantic, 40% Lexical) & Filtering
        fused_results = []
        for idx, chunk in enumerate(self.chunks):
            # Apply Metadata Filter
            if doc_type_filter != "All Documents" and chunk.doc_type != doc_type_filter:
                continue
                
            f_score = faiss_scores.get(idx, 0.0)
            b_score = bm25_scores.get(idx, 0.0)
            
            # Combine scores if either found it relevant
            if f_score > 0 or b_score > 0:
                final_score = (0.6 * f_score) + (0.4 * b_score)
                fused_results.append((chunk, final_score))
                
        # Sort by final score descending
        fused_results.sort(key=lambda x: x[1], reverse=True)
        
        return fused_results[:top_k]
