from app.cleaner import TextCleaner
from app.models import Document

def test_cleaner_removes_excessive_whitespace():
    doc = Document(source="test.txt", page=1, text="This    has  too   many spaces.\n\n\n\nAnd newlines.")
    cleaned = TextCleaner.clean(doc)
    assert cleaned.text == "This has too many spaces.\n\nAnd newlines."

def test_cleaner_preserves_metadata():
    doc = Document(source="test.pdf", page=5, text="Hello", metadata={"size": 10})
    cleaned = TextCleaner.clean(doc)
    assert cleaned.source == "test.pdf"
    assert cleaned.page == 5
    assert cleaned.metadata == {"size": 10}
