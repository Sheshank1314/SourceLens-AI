from app.models import Answer
from app.loader import DocumentLoader
from app.cleaner import TextCleaner
from app.chunker import DocumentChunker
from app.embeddings import EmbeddingGenerator
from app.vector_store import VectorStore
from app.retriever import SemanticRetriever
from app.research_engine import ResearchEngine
from app.prompt_builder import PromptBuilder
from app.llm import LLMClient
from app.validator import ResponseValidator
from app.citations import CitationEngine
from app.logger import get_logger
from app.config import DATA_DIR, TOP_K
import time

logger = get_logger(__name__)

class SourceLensPipeline:
    """
    The orchestrator that connects all modules together into a seamless workflow.
    """
    def __init__(self):
        logger.info("Initializing SourceLens Pipeline...")
        # Initialize Core Components
        self.loader = DocumentLoader(DATA_DIR / "documents")
        self.chunker = DocumentChunker()
        self.embedder = EmbeddingGenerator()
        self.vector_store = VectorStore()
        
        # Initialize Research Components
        self.retriever = SemanticRetriever(self.embedder, self.vector_store)
        self.research_engine = ResearchEngine(self.retriever)
        
        # Initialize LLM Components
        self.llm = LLMClient()
        self.validator = ResponseValidator()

    def build_knowledge_base(self):
        """Loads documents, chunks them, embeds them, and builds the FAISS index."""
        logger.info("Starting Knowledge Base Build...")
        
        # 1. Load Documents
        raw_docs = self.loader.load_all()
        if not raw_docs:
            logger.warning("No documents found to process. Knowledge base is empty.")
            return
            
        # 2. Clean Documents
        cleaned_docs = TextCleaner.clean_all(raw_docs)
        
        # Extract chunks
        all_chunks = self.chunker.chunk_documents(cleaned_docs)
            
        if not all_chunks:
            logger.warning("No documents found or no valid chunks could be generated. Please add files to data/documents/")
            return
            
        # 4. Generate Embeddings
        texts_to_embed = [c.text for c in all_chunks]
        embeddings = self.embedder.generate(texts_to_embed)
        
        # 5. Build and Save Vector Store
        self.vector_store.build_index(embeddings, all_chunks)
        self.vector_store.save()
        logger.info("Knowledge Base Build Complete.")

    def load_knowledge_base(self) -> bool:
        """Loads an existing FAISS index from disk."""
        return self.vector_store.load()

    def query(self, question: str, doc_type_filter: str = "All Documents") -> Answer:
        """Executes the full RAG pipeline for a given user question."""
        logger.info(f"Processing query: {question} (Filter: {doc_type_filter})")
        t0 = time.time()
        
        # 1. Research Engine retrieves and formats context
        research_result = self.research_engine.conduct_research(question, top_k=TOP_K, doc_type_filter=doc_type_filter)
        t_retrieval = time.time()
        
        context_string = research_result["context_string"]
        raw_chunks = research_result["raw_chunks"]
        
        has_context = len(raw_chunks) > 0
        
        # 2. Build Prompt
        prompt = PromptBuilder.build(question, context_string)
        
        # 3. Call LLM
        t_llm_start = time.time()
        raw_answer = self.llm.generate(prompt)
        t_llm_end = time.time()
        
        # 4. Validate Response
        validated_answer = self.validator.validate(raw_answer, has_context)
        
        # 5. Generate Citations & Confidence
        citations = CitationEngine.generate_citations(raw_chunks)
        
        if has_context:
            unique_sources = len(set([c.chunk.source for c in raw_chunks]))
            avg_sim = sum([c.similarity_score for c in raw_chunks]) / len(raw_chunks) if raw_chunks else 0
            
            if len(raw_chunks) >= 3 and avg_sim > 0.7:
                confidence = "High"
            else:
                confidence = "Medium"
                
            confidence_reason = f"{len(raw_chunks)} retrieved chunks from {unique_sources} independent document(s). Avg similarity: {avg_sim:.2f}."
        else:
            confidence = "Low"
            confidence_reason = "No relevant evidence found in the vector store."
            
        t_total_end = time.time()
        
        # 6. Construct Final Answer Object
        return Answer(
            question=question,
            answer=validated_answer,
            confidence=confidence,
            confidence_reason=confidence_reason,
            evidence_summary=f"Found {len(raw_chunks)} relevant chunks.",
            sources=citations,
            limitations="The system relies entirely on provided documents. Interpretations may be constrained by context boundaries." if has_context else "No relevant documents found.",
            retrieval_time=round(t_retrieval - t0, 3),
            llm_time=round(t_llm_end - t_llm_start, 3),
            total_time=round(t_total_end - t0, 3)
        )

    def get_stats(self) -> dict:
        """Returns statistics about the knowledge base for the CLI."""
        if self.vector_store.index is None:
            return {"status": "Empty. Please run 'build' command."}
            
        unique_sources = set([c.source for c in self.vector_store.chunks])
        
        return {
            "status": "Ready",
            "documents": len(unique_sources),
            "chunks": len(self.vector_store.chunks),
            "embedding_dimension": self.vector_store.index.d,
            "vector_count": self.vector_store.index.ntotal,
            "embedding_model": "all-MiniLM-L6-v2",
            "vector_store": "FAISS",
            "retriever": "Hybrid (BM25 + FAISS)",
            "llm": "Llama 3.3 70B"
        }
