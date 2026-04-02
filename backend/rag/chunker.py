# chunker.py
from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_cv(cv_text: str, user_id: str, chunk_size: int = 500, chunk_overlap: int = 100) -> list[dict]:
    """
    Split CV text into overlapping chunks.

    Why these specific values?
    - chunk_size=500: Large enough to hold a full job experience entry
    - chunk_overlap=100: Overlap prevents cutting a sentence mid-thought
      and losing context at boundaries

    Returns a list of dicts with text + metadata.
    Metadata is CRITICAL — it tells ChromaDB which user this chunk belongs to,
    so multiple users can store CVs in the same vector DB.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " "] # tries these in order
    )

    chunks = splitter.split_text(cv_text)

    # Wrap each chunk with metadata for filtering later
    return [
        {
            "text": chunk,
            "metadata": {
                "user_id": user_id,
                "chunk_index": i,
                "source": "cv"
            }
        }
        for i, chunk in enumerate(chunks)
    ]