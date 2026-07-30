import fitz  # PyMuPDF
from pathlib import Path
from typing import List

from app.models import Document
from app.logger import get_logger

logger = get_logger(__name__)

class DocumentLoader:
    """
    Responsible for loading documents (PDF, TXT, MD) from a directory 
    and returning standardized Document objects.
    """
    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir)

    def load_all(self) -> List[Document]:
        """
        Loads all supported documents from the configured directory.
        """
        documents = []
        if not self.data_dir.exists():
            logger.error(f"Data directory not found: {self.data_dir}")
            return documents

        logger.info(f"Scanning directory: {self.data_dir}")
        for file_path in self.data_dir.glob("**/*"):
            if file_path.is_file():
                ext = file_path.suffix.lower()
                if ext == ".pdf":
                    documents.extend(self._load_pdf(file_path))
                elif ext in [".txt", ".md"]:
                    documents.extend(self._load_text(file_path))
                else:
                    logger.warning(f"Unsupported file type skipped: {file_path.name}")
                    
        logger.info(f"Loaded {len(documents)} document pages/sections in total.")
        return documents

    def _load_pdf(self, file_path: Path) -> List[Document]:
        docs = []
        try:
            logger.info(f"Reading PDF: {file_path.name}")
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                # Only append if the page actually contains text
                if text.strip():
                    docs.append(Document(
                        source=file_path.name,
                        page=page_num + 1,
                        text=text,
                        doc_type="Research Papers",
                        metadata={"file_size": file_path.stat().st_size}
                    ))
            logger.info(f"Extracted {len(doc)} pages from {file_path.name}")
        except Exception as e:
            logger.error(f"Failed to read PDF {file_path.name}. Reason: {e}")
        return docs

    def _load_text(self, file_path: Path) -> List[Document]:
        docs = []
        try:
            logger.info(f"Reading text/markdown file: {file_path.name}")
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
                if text.strip():
                    doc_type = "Markdown Guides" if file_path.suffix.lower() == ".md" else "TXT Guides"
                    docs.append(Document(
                        source=file_path.name,
                        page=1, # Default to page 1 for text files
                        text=text,
                        doc_type=doc_type,
                        metadata={"file_size": file_path.stat().st_size}
                    ))
            logger.info(f"Extracted content from {file_path.name}")
        except Exception as e:
            logger.error(f"Failed to read file {file_path.name}. Reason: {e}")
        return docs
