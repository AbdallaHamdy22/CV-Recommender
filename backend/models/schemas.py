# backend/models/schemas.py
from pydantic import BaseModel, EmailStr
from datetime import datetime


# ── Auth schemas ───────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    """What the client sends to /auth/register"""
    email:     EmailStr
    full_name: str
    password:  str


class LoginResponse(BaseModel):
    """What we send back after successful login"""
    access_token: str
    token_type:   str = "bearer"


class UserResponse(BaseModel):
    """Safe user representation — never exposes hashed_password"""
    id:         str
    email:      str
    full_name:  str
    created_at: datetime

    class Config:
        from_attributes = True  # allows building from SQLAlchemy model


# ── CV Analysis schemas ────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """What the client sends to /cv/analyze"""
    job_description: str


class AnalyzeResponse(BaseModel):
    """
    Mirrors CVAnalysisResult from output_schema.py
    but is the HTTP response shape — kept separate
    so RAG internals stay decoupled from the API layer.
    """
    suitability_score:   int
    suitability_verdict: str
    matched_skills:      list[str]
    missing_skills:      list[str]
    skills_to_add:       list[str]
    summary:             str


class CVUploadResponse(BaseModel):
    """Confirmation after a CV is uploaded and stored"""
    message:    str
    user_id:    str
    chunk_count: int
"""

## Why two separate schema files?

Here's the confusion point made concrete with the register flow:

Client sends JSON
{
  "email": "john@gmail.com",        ← RegisterRequest validates this
  "full_name": "John",              ← rejects if email is invalid format
  "password": "secret123"           ← rejects if any field is missing
}
        │
        ▼
  RegisterRequest (schemas.py)      ← Pydantic: validates + parses
        │
        ▼
  hash the password
        │
        ▼
  User (user.py)                    ← SQLAlchemy: writes to DB
  {
    id: 1,
    email: "john@gmail.com",
    full_name: "John",
    hashed_password: "$2b$12$..."   ← never the raw password
    created_at: 2024-01-01
  }
        │
        ▼
  UserResponse (schemas.py)         ← Pydantic: shapes what client gets back
  {
    id: 1,
    email: "john@gmail.com",        ← hashed_password is intentionally absent
    full_name: "John",
    created_at: "2024-01-01"
  }
  """