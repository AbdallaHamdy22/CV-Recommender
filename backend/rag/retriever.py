import re
import chromadb
from rag.embedder import load_embedder
from langchain_chroma import Chroma
from langchain_core.documents import Document

embedder = load_embedder()  # loaded once

def _sanitize_collection_name(user_id: str) -> str:
    """
    ChromaDB collection names only allow alphanumerics, hyphens, underscores.
    Converts anything else to underscores.
    e.g. "john.doe@gmail.com" → "john_doe_gmail_com"
    """
    return re.sub(r"[^a-zA-Z0-9_-]", "_", user_id)

def _chunks_to_documents(chunks: list[dict]) -> list[Document]:
    """
    Converts our internal chunk dicts into LangChain Document objects.
    Chroma.from_documents() requires Document objects, not raw dicts.
    """
    return [
        Document(
            page_content=chunk["text"],
            metadata=chunk["metadata"]
        )
        for chunk in chunks
    ]

def store_cv(chunks: list[dict], user_id: str) -> Chroma:
    """
    Embeds and stores CV chunks in ChromaDB.
    - Each user gets their own collection (isolated namespace)
    - Persistence is automatic via persist_directory
    - Returns the vectorstore so it can be used for retrieval immediately
    """
    collection_name = _sanitize_collection_name(user_id)
    documents = _chunks_to_documents(chunks)

    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embedder,
        collection_name=collection_name,
        persist_directory="./chroma_db"  # auto-persisted, no .persist() needed
    )
    return vectorstore

def load_cv(user_id: str) -> Chroma:
    """
    Loads an existing user's CV vectorstore from disk.
    Use this on subsequent runs instead of re-embedding from scratch.
    """
    collection_name = _sanitize_collection_name(user_id)

    return Chroma(
        collection_name=collection_name,
        embedding_function=embedder,
        persist_directory="./chroma_db"
    )

def user_already_has_cv(user_id: str) -> bool:
    """
    More robust check — confirms the collection exists AND has documents in it.
    Guards against half-written collections from crashed sessions.
    """
    try:
        client = chromadb.PersistentClient(path="./chroma_db")
        collection_name = _sanitize_collection_name(user_id)
        collection = client.get_collection(name=collection_name)
        return collection.count() > 0  # must have at least 1 chunk
    except Exception:
        return False

def get_retriever(vectorstore: Chroma, k: int = 5):
    """
    Wraps the vectorstore as a LangChain retriever.

    k=5 means: return the 5 most semantically similar CV chunks
    to the job description query. You can tune this later.
    """
    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )