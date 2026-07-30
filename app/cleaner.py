import re
from app.models import Document
from app.logger import get_logger

logger = get_logger(__name__)

class TextCleaner:
    """
    Cleans raw document text by standardizing whitespace and removing noise,
    without altering the actual wording (to preserve citation accuracy).
    """
    @staticmethod
    def clean(document: Document) -> Document:
        text = document.text
        
        # Remove repeated spaces/tabs
        text = re.sub(r'[ \t]+', ' ', text)
        
        # Remove excessive blank lines (replace 3+ newlines with exactly 2)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Trim leading and trailing whitespace
        text = text.strip()
        
        return Document(
            source=document.source,
            page=document.page,
            text=text,
            metadata=document.metadata
        )

    @staticmethod
    def clean_all(documents: list[Document]) -> list[Document]:
        logger.info(f"Cleaning {len(documents)} documents...")
        return [TextCleaner.clean(doc) for doc in documents]
