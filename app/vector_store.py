import faiss
import numpy as np
import pickle
from pathlib import Path
from typing import List, Tuple

from app.models import Chunk
from app.config import VECTOR_STORE_DIR
from app.logger import get_logger

logger = get_logger(__name__)

class VectorStore:
    """
    Manages the FAISS index for storing and retrieving vector embeddings.
    """
    def __init__(self, index_name: str = "sourcelens"):
        self.index_path = Path(VECTOR_STORE_DIR) / f"{index_name}.index"
        self.meta_path = Path(VECTOR_STORE_DIR) / f"{index_name}_meta.pkl"
        self.index = None
        self.chunks: List[Chunk] = []

    def build_index(self, embeddings: np.ndarray, chunks: List[Chunk]):
        if len(embeddings) == 0:
            logger.warning("No embeddings provided to build index.")
            return

        dimension = embeddings.shape[1]
        
        # IndexFlatL2 is a simple exact search index (L2 distance)
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        self.chunks = chunks
        
        logger.info(f"FAISS index built with {self.index.ntotal} vectors.")

    def save(self):
        if self.index is None:
            logger.error("Cannot save empty index.")
            return
            
        faiss.write_index(self.index, str(self.index_path))
        with open(self.meta_path, "wb") as f:
            pickle.dump(self.chunks, f)
        logger.info(f"Saved FAISS index and metadata to {VECTOR_STORE_DIR}")

    def load(self) -> bool:
        if not self.index_path.exists() or not self.meta_path.exists():
            logger.warning("No saved FAISS index found. A new one must be built.")
            return False
            
        self.index = faiss.read_index(str(self.index_path))
        with open(self.meta_path, "rb") as f:
            self.chunks = pickle.load(f)
            
        logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors.")
        return True

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Tuple[Chunk, float]]:
        if self.index is None:
            logger.error("Index not loaded or built. Cannot search.")
            return []
            
        # FAISS search returns distances and indices
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.chunks):
                # Convert L2 distance to a normalized similarity score between [0, 1]
                # for easier UX understanding
                distance = distances[0][i]
                sim_score = 1.0 / (1.0 + distance)
                results.append((self.chunks[idx], float(sim_score)))
                
        return results
