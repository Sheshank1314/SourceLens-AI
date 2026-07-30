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

- **No LangChain for core pipeline**: Chose to implement the FAISS integration, embeddings, and LLM calls natively. This proves a fundamental understanding of vector math, chunking, and prompt engineering, avoiding the "magic" of abstraction layers.
- **Strong Typing**: Using Dataclasses enforces a strict schema for citations, ensuring that by the time data reaches the output formatter, the source and page number are guaranteed to exist.

### Sprint 2: Document Processing
- **`app/loader.py`**: Created `DocumentLoader` to ingest files from the `data/documents/` directory. Supported formats are `.pdf` (via PyMuPDF), `.txt`, and `.md`.
- **Metadata Extraction**: The loader captures the original `source` file name and `page` number for every extracted segment of text. Corrupted or unsupported files are safely caught in a try/except block and logged without crashing the system.

### Sprint 3: Knowledge Base
- **`app/cleaner.py`**: Implemented `TextCleaner` to sanitize text using regex (removing multi-newlines and excessive whitespace) while preserving semantic meaning.
- **`app/chunker.py`**: Built a custom semantic chunker `DocumentChunker` instead of relying on Langchain. It attempts to split on paragraph or sentence boundaries using a sliding window rather than hard character cuts.
- **`app/embeddings.py`**: Integrated `SentenceTransformers` (`all-MiniLM-L6-v2`) natively to generate vectors.
- **`app/vector_store.py`**: Implemented a local vector database using `faiss-cpu`. It supports building, saving, loading, and querying `IndexFlatL2` exact search indices, mapping vectors back to their typed `Chunk` dataclasses.

### Sprint 4: Research Engine
- **`app/retriever.py`**: Built `SemanticRetriever` to bridge the gap between user queries (which get embedded) and the FAISS vector store. Returns strict `RetrievedChunk` objects.
- **`app/research_engine.py`**: Implemented the "Brain" of the retrieval phase. It takes the raw retrieved chunks, deduplicates overlapping passages, sorts them by relevance, and formats them into a clean string `context_string` explicitly tagged with Source and Page metadata for the LLM prompt.

### Sprint 5: LLM Layer
- **`app/prompt_builder.py`**: Created a highly structured prompt template that strictly enforces rules against hallucination (e.g. telling the LLM to admit when it lacks info).
- **`app/llm.py`**: Encapsulated the Groq API call inside `LLMClient`. This means if we ever want to swap Groq for OpenAI, we only change one file.
- **`app/validator.py`**: Added a `ResponseValidator` that runs a heuristic check on the LLM's output. If the LLM returns a confident answer despite being given an empty context, the validator overrides the response to prevent hallucination.

### Sprint 6: Output Layer
- **`app/citations.py`**: Added `CitationEngine` to transform retrieved chunks into structured, enumerated source references (including exact file names and page numbers).
- **`app/formatter.py`**: Built `ResponseFormatter` to render the final `Answer` dataclass into a professional, segmented text output suitable for the CLI.
- **`app/pipeline.py`**: Created `SourceLensPipeline`, the central orchestrator. It wires together the `DocumentLoader`, `DocumentChunker`, `VectorStore`, `ResearchEngine`, and `LLMClient` into two clean methods: `build_knowledge_base()` and `query(question)`.

### Sprint 7: CLI Entry Point
- **`main.py`**: Implemented a clean, user-facing Command Line Interface using `argparse`. It exposes two intuitive commands:
  - `python main.py build`: To ingest all documents in `data/documents/` and build the vector database.
  - `python main.py ask "question"`: To run the full RAG pipeline and print the formatted response to the terminal.

### Sprint 8: Testing
- **Unit Tests**: Added `tests/test_cleaner.py` and `tests/test_chunker.py` to verify the logic of our text processing pipeline without needing an LLM or Vector Store.
- **Sample Data**: Added a small markdown/text file (`AI_Guide.txt`) into `data/documents/` to run end-to-end integration tests.

### Sprint 9: Documentation
- **`README.md`**: Wrote a professional, recruiter-facing `README.md`. It highlights the architectural decisions (like dropping LangChain for the core pipeline), provides clear installation instructions, and lists future improvements.

### Sprint 10: Submission Wrap-Up
- **Final Walkthrough**: Generated `walkthrough.md` to summarize the project accomplishments and provide interview guidance. 

### Sprint 11: Polish & Recruiter Optimization
- **Interactive CLI**: Re-wrote `main.py` to open a 4-option Interactive Menu when run without arguments, making it feel like a real application rather than a script. Added a Knowledge Base Statistics viewer.
- **Timing Metrics**: Updated `pipeline.py` to capture and return exact latency for the Retrieval and LLM Generation phases.
- **Enhanced Formatting**: Updated `prompt_builder.py` and `formatter.py` to output a structured **Research Report** (Executive Summary, Detailed Answer, Sources & Confidence, Timing Metrics).
- **CI/CD**: Added a GitHub Actions workflow (`.github/workflows/pytest.yml`) to run tests automatically.
- **README Visuals**: Added a Mermaid architecture diagram and a Sample Output snippet to the `README.md`.
