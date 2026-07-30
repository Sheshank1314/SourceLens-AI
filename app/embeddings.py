import numpy as np
from typing import List
from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL
from app.logger import get_logger

logger = get_logger(__name__)

class EmbeddingGenerator:
    """
    Generates semantic vector embeddings for text chunks using local models.
    """
    def __init__(self, model_name: str = EMBEDDING_MODEL):
        logger.info(f"Loading embedding model: {model_name} (this may take a moment on first run)...")
        # We load the model locally so we don't pay API costs for embedding
        self.model = SentenceTransformer(model_name)
        logger.info("Embedding model loaded successfully.")

    def generate(self, texts: List[str]) -> np.ndarray:
        """Generates embeddings for a batch of text chunks."""
        if not texts:
            return np.array([])
            
        logger.info(f"Generating embeddings for {len(texts)} chunks...")
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embeddings
    
    def generate_query(self, query: str) -> np.ndarray:
        """Generates an embedding for a single user query."""
        # Using a list with one item returns a 2D array: shape (1, hidden_dim)
        return self.model.encode([query], convert_to_numpy=True, show_progress_bar=False)
