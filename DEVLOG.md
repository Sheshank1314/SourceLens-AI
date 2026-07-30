# SourceLens AI Development Log

## Day 1

### Phase 1: Environment Setup
- Created project directory structure (`app/`, `data/`, `tests/`, etc.).
- Initialized Git repository.
- Created virtual environment `.venv` and installed dependencies (Sentence Transformers, FAISS, PyMuPDF, Groq, etc.).
- Set up `.gitignore` and `requirements.txt`.

### Sprint 1: Core Infrastructure
- **`app/config.py`**: Centralized configuration management using `python-dotenv`. Added settings for model names, hyperparameters (`TOP_K`, `CHUNK_SIZE`), and directory paths.
- **`app/logger.py`**: Configured professional logging using `rich` instead of standard `print()` statements for readable pipeline tracing.
- **`app/models.py`**: Implemented strict dataclasses (`Document`, `Chunk`, `RetrievedChunk`, `Answer`) to ensure type safety and data integrity across the pipeline. This avoids dictionary-key typos.

### Design Decisions
- **No LangChain for core pipeline**: Chose to implement the FAISS integration, embeddings, and LLM calls natively. This proves a fundamental understanding of vector math, chunking, and prompt engineering, avoiding the "magic" of abstraction layers.
- **Strong Typing**: Using Dataclasses enforces a strict schema for citations, ensuring that by the time data reaches the output formatter, the source and page number are guaranteed to exist.
