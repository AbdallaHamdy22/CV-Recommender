# embedder.py
from langchain_huggingface import HuggingFaceEmbeddings

def load_embedder() -> HuggingFaceEmbeddings:
    """
    Loads the embedding model once and returns it.
    Call this once at startup and pass it around —
    never instantiate inside a loop or per-request function.

    all-MiniLM-L6-v2:
    - 80MB, runs fast on CPU and GPU
    - 384-dimensional embeddings
    - Great balance of speed vs quality for semantic search
    """
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cuda"},   # uses your NVIDIA GPU
        encode_kwargs={"normalize_embeddings": True}  # cosine similarity works better normalized
    )