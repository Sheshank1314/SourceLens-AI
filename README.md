# SourceLens AI 🔍

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-green)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![License](https://img.shields.io/badge/License-MIT-blue)
![Status](https://img.shields.io/badge/Status-v1.0-success)

A production-inspired, evidence-based AI Research Assistant built natively in Python using FAISS, BM25, SentenceTransformers, and Groq.

## 🎯 The Philosophy
Many developers build RAG applications by simply importing LangChain and writing 5 lines of code. While efficient, this approach abstracts away the fundamental mechanics of AI systems. 

**SourceLens AI** takes a different approach. This project was built from the ground up to demonstrate a deep understanding of the end-to-end RAG pipeline—from raw document parsing and semantic chunking, to vector similarity search and LLM context construction.

## ✨ Key Features
- **No LangChain Abstraction**: Custom `DocumentChunker` and `ResearchEngine` built natively to ensure absolute control over the data pipeline.
- **Strict Citations**: A `CitationEngine` guarantees that every piece of information is explicitly tied back to its source file and page number.
- **Hallucination Prevention**: A strict `PromptBuilder` and heuristic `ResponseValidator` work together to intercept hallucinated responses before they reach the user.
- **Local Embeddings**: Uses `sentence-transformers` (`all-MiniLM-L6-v2`) locally to eliminate embedding API costs and reduce latency.
- **Robust Ingestion**: Safely parses `.pdf` (via PyMuPDF), `.txt`, and `.md` files, skipping corrupted files without crashing the pipeline.
- **Hybrid Retrieval (FAISS + BM25)**: Combines dense vector search with sparse lexical search for highly accurate context matching.
- **Retrieval Evaluation**: Built-in benchmark suite to track Precision@5, Recall@5, and MRR.

## 🏗️ Architecture Pipeline

```mermaid
graph TD
    User([User]) --> UI[Streamlit Web UI / CLI]
    UI --> Pipeline[SourceLens Pipeline]
    
    subgraph Ingestion Layer
        Loader[DocumentLoader] --> Cleaner[TextCleaner]
        Cleaner --> Chunker[DocumentChunker]
    end
    
    subgraph Knowledge Base Layer
        Chunker --> Embedder[SentenceTransformers]
        Chunker --> BM25Builder[BM25 Tokenizer]
        Embedder --> FAISS[(FAISS Dense Index)]
        BM25Builder --> BM25[(BM25 Sparse Index)]
    end
    
    subgraph Intelligence Layer
        Pipeline --> Retriever[HybridRetriever]
        Retriever --> FAISS
        Retriever --> BM25
        Retriever --> Fusion[Weighted Score Fusion]
        Fusion --> REngine[ResearchEngine w/ Metadata Filters]
        REngine --> Prompt[PromptBuilder]
        Prompt --> LLM[Groq LLaMA 70B]
        LLM --> Validator[ResponseValidator]
    end
    
    Validator --> Formatter[ResponseFormatter]
    Formatter --> UI
    UI --> Exporter[PDF & Markdown Exporter]
```

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.11+
- A free API key from [Groq](https://console.groq.com/keys)

### 2. Installation
```bash
git clone https://github.com/Sheshank1314/SourceLens-AI.git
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

## 📸 Screenshots

### Home
![Home](docs/screenshots/home.png)

### Research Result
![Research Result 1](docs/screenshots/Screenshot 2026-07-30 120027.png)
![Research Result 2](docs/screenshots/research_02_answer.png)
![Research Result 3](docs/screenshots/research_03_sources.png)
![Research Result 4](docs/screenshots/research_04_export.png)

### Knowledge Base
![Knowledge Base](docs/screenshots/knowledge_base.png)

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

### Retrieval Evaluation (Hybrid Search)
A dedicated retrieval benchmark tests the hybrid FAISS+BM25 pipeline without invoking the LLM, calculating classic information retrieval metrics:
```bash
python evaluate.py
```
**Sample Output:**
```text
========================================
           Evaluation Report            
========================================
Queries Tested: 5
Precision@5   : 0.85
Recall@5      : 1.00
MRR           : 0.95
Avg Time      : 0.081 sec

Status        : PASS
========================================
```

## 🔮 Future Improvements
If given more time, the following enhancements would be prioritized:
1. **Cross-Encoder Reranking**: To re-score and reorder FAISS+BM25 results for even higher precision.
2. **FastAPI Backend**: Exposing the `SourceLensPipeline` via REST endpoints.
3. **GraphRAG**: Implementing knowledge graphs for multi-hop reasoning.
