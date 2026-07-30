# SourceLens AI 🔍

An enterprise-grade, evidence-based AI Research Assistant built natively in Python using FAISS, SentenceTransformers, and Groq.

## 🎯 The Philosophy
Many developers build RAG applications by simply importing LangChain and writing 5 lines of code. While efficient, this approach abstracts away the fundamental mechanics of AI systems. 

**SourceLens AI** takes a different approach. This project was built from the ground up to demonstrate a deep understanding of the end-to-end RAG pipeline—from raw document parsing and semantic chunking, to vector similarity search and LLM context construction.

## ✨ Key Features
- **No LangChain Abstraction**: Custom `DocumentChunker` and `ResearchEngine` built natively to ensure absolute control over the data pipeline.
- **Strict Citations**: A `CitationEngine` guarantees that every piece of information is explicitly tied back to its source file and page number.
- **Hallucination Prevention**: A strict `PromptBuilder` and heuristic `ResponseValidator` work together to intercept hallucinated responses before they reach the user.
- **Local Embeddings**: Uses `sentence-transformers` (`all-MiniLM-L6-v2`) locally to eliminate embedding API costs and reduce latency.
- **Robust Ingestion**: Safely parses `.pdf` (via PyMuPDF), `.txt`, and `.md` files, skipping corrupted files without crashing the pipeline.

## 🏗️ Architecture Pipeline

```mermaid
graph TD
    User([User]) --> CLI[Interactive CLI]
    CLI --> Pipeline[SourceLens Pipeline]
    
    subgraph Ingestion Layer
        Loader[DocumentLoader] --> Cleaner[TextCleaner]
        Cleaner --> Chunker[DocumentChunker]
    end
    
    subgraph Knowledge Base Layer
        Chunker --> Embedder[SentenceTransformers]
        Embedder --> FAISS[(FAISS Index)]
    end
    
    subgraph Intelligence Layer
        Pipeline --> Retriever[SemanticRetriever]
        Retriever --> FAISS
        Retriever --> REngine[ResearchEngine]
        REngine --> Prompt[PromptBuilder]
        Prompt --> LLM[Groq LLaMA 70B]
        LLM --> Validator[ResponseValidator]
    end
    
    Validator --> Formatter[ResponseFormatter]
    Formatter --> User
```

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.11+
- A free API key from [Groq](https://console.groq.com/keys)

### 2. Installation
```bash
git clone <your-repo-url>
cd SourceLens-AI

# Create virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# Mac/Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Rename `.env.example` to `.env` and add your Groq API key:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Usage

**Step 1: Build the Knowledge Base**
Place your PDF, TXT, or Markdown files into `data/documents/` (a sample is provided), then run:
```bash
python main.py build
```

**Step 2: Ask Questions**
```bash
python main.py ask "What is Retrieval-Augmented Generation?"
```

## 📊 Sample Output
```text
==============================================================
QUESTION
==============================================================
What is Retrieval-Augmented Generation?

==============================================================
RESEARCH REPORT
==============================================================
EXECUTIVE SUMMARY
Retrieval-Augmented Generation (RAG) is a technique that empowers generative artificial intelligence models with information retrieval capabilities. It ensures that the model responds to user queries by referencing a specified set of documents.

DETAILED ANSWER
- RAG modifies interactions with large language models (LLMs).
- It prevents hallucinations by forcing the model to explicitly cite the retrieved context.
- Because of its reliability, it has become a critical pattern in enterprise AI systems.

==============================================================
SOURCES & CONFIDENCE
==============================================================
Confidence Level: High
Reason: 5 retrieved chunks from 2 independent document(s). Avg similarity: 0.91.

[1] AI_Guide.txt (Page 1) - Relevance: 0.92
[2] Research.pdf (Page 12) - Relevance: 0.88

==============================================================
TIMING METRICS
==============================================================
Retrieval: 0.12s | LLM: 1.45s | Total: 1.57s
==============================================================
```

## 🧠 Engineering Decisions

### Why not LangChain?
I implemented the retrieval pipeline directly using FAISS and Sentence Transformers so that every stage of the RAG pipeline is transparent, testable, and easy to explain during review.

### Why FAISS?
Lightweight, local, and provides extremely fast exact-search L2 similarity matching suitable for a standalone research agent.

### Why Sentence Transformers?
Runs locally, provides high-quality semantic embeddings without external API latency, and avoids embedding API costs entirely.

### Why Groq?
Low latency and generous rate limits made it suitable for this prototype without requiring local GPU compute for a 70B parameter model.

## 🧪 Testing
Unit tests are included to verify the text processing logic without requiring an LLM or Vector Store.
```bash
pytest
```

## 🔮 Future Improvements
If given more than 24 hours, the following enhancements would be prioritized:
1. **Cross-Encoder Reranking**: To re-score and reorder FAISS results for higher precision.
2. **FastAPI Backend**: Exposing the `SourceLensPipeline` via REST endpoints.
3. **Hybrid Search**: Combining FAISS dense search with BM25 sparse search for keyword accuracy.
