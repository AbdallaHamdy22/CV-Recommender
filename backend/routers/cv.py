# backend/routers/cv.py
import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from core.database import get_db
from core.auth import get_current_user
from models.user import User
from models.schemas import AnalyzeRequest, AnalyzeResponse, CVUploadResponse

# RAG imports
from rag.parser import CVParser
from rag.chunker import chunk_cv
from rag.retriever import store_cv, load_cv, get_retriever, user_already_has_cv
from rag.chain import build_chain, analyze

router = APIRouter(prefix="/cv", tags=["CV"])

UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=CVUploadResponse)
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Accepts a PDF or DOCX CV, parses it, chunks it,
    embeds it and stores it in ChromaDB under the user's id.

    Why save to disk first?
    Uploaded files arrive as streams — we save temporarily
    so our file-based parsers (pdfplumber, docx) can read them.
    We delete the file immediately after parsing.

    Protected — requires valid JWT.
    """
    # 1. Validate filename + type
    filename = file.filename
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a filename"
        )

    ext = os.path.splitext(filename)[-1].lower()
    if ext not in {".pdf", ".docx"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are supported"
        )

    # 2. Save file temporarily to disk
    temp_path = os.path.join(UPLOAD_DIR, f"user_{current_user.id}{ext}")
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # 3. Parse → chunk → embed → store
        cv_text = CVParser(temp_path).parse()

        if not cv_text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not extract text from file. Is it a scanned PDF?"
            )

        chunks = chunk_cv(cv_text, user_id=str(current_user.id))
        store_cv(chunks, user_id=str(current_user.id))

    finally:
        # 4. Always delete temp file — even if parsing crashed
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return CVUploadResponse(
        message="CV uploaded and stored successfully",
        user_id=str(current_user.id),
        chunk_count=len(chunks)
    )


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_cv(
    payload: AnalyzeRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Runs the RAG pipeline against the user's stored CV
    and the provided job description.

    Flow:
    1. Check user has an uploaded CV in ChromaDB
    2. Load vectorstore from disk
    3. Build retriever + chain
    4. Run analysis
    5. Return structured result

    Protected — requires valid JWT.
    """
    # 1. Check CV exists for this user
    if not user_already_has_cv(str(current_user.id)):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No CV found. Please upload your CV first."
        )

    # 2. Load vectorstore
    vectorstore = load_cv(str(current_user.id))

    # 3. Build chain
    retriever = get_retriever(vectorstore, k=5)
    chain = build_chain(retriever)

    # 4. Run analysis
    result = analyze(chain, payload.job_description)

    # 5. Return — map RAG output to API response schema
    return AnalyzeResponse(
        suitability_score=result.suitability_score,
        suitability_verdict=result.suitability_verdict,
        matched_skills=result.matched_skills,
        missing_skills=result.missing_skills,
        skills_to_add=result.skills_to_add,
        summary=result.summary
    )


@router.delete("/delete", status_code=204)
def delete_cv(current_user: User = Depends(get_current_user)):
    """
    Deletes the user's stored CV from ChromaDB.
    Useful when the user wants to upload a new version.
    """
    import chromadb
    import re

    collection_name = re.sub(r"[^a-zA-Z0-9_-]", "_", str(current_user.id))

    try:
        client = chromadb.PersistentClient(path="./chroma_db")
        client.delete_collection(name=collection_name)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No CV found to delete."
        )