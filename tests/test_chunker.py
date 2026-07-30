from app.chunker import DocumentChunker
from app.models import Document

def test_chunker_splits_large_text():
    # 50 words
    text = "Word " * 50
    doc = Document(source="test.txt", page=1, text=text)
    
    # Very small chunk size to force split
    chunker = DocumentChunker(chunk_size=100, chunk_overlap=20)
    chunks = chunker.chunk_documents([doc])
    
    assert len(chunks) > 1
    assert chunks[0].source == "test.txt"
    assert chunks[0].page == 1
    assert chunks[0].chunk_number == 0

def test_chunker_handles_empty_text():
    doc = Document(source="empty.txt", page=1, text="   ")
    chunker = DocumentChunker()
    chunks = chunker.chunk_documents([doc])
    assert len(chunks) == 0
