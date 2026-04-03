from pathlib import Path
from rag.chunker import chunk_cv
from rag.parser import CVParser, JDParser
from rag.chain import build_chain, analyze
from rag.retriever import store_cv, load_cv, get_retriever, user_already_has_cv

# ── Config ────────────────────────────────────────────
USER_ID = "abdalla" # => Must be replaced with the user's actual ID.

# BASE_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = Path(__file__).resolve().parent

CV_PATH = (f"{BASE_DIR}\\data\\CV.pdf")
JD_SOURCE = (f"{BASE_DIR}\\data\\JD.txt")

# ── Parse ─────────────────────────────────────────────
jd_text = JDParser().parse(JD_SOURCE)

# ── Load or Store CV ──────────────────────────────────
## Embedding and Storing the CV in a Vector Store
if user_already_has_cv(USER_ID):
    # print("✅ CV found in DB — loading from disk")
    vectorstore = load_cv(USER_ID)
else:
    # print("📄 New CV — parsing, chunking, embedding...")
    cv_text = CVParser(CV_PATH).parse()
    chunks  = chunk_cv(cv_text, USER_ID)
    vectorstore = store_cv(chunks, USER_ID)

# ── Build Chain ───────────────────────────────────────
retriever = get_retriever(vectorstore, k=5)
chain     = build_chain(retriever)

# ── Analyze ───────────────────────────────────────────
# print("🔍 Analyzing CV against Job Description...\n")
result = analyze(chain, jd_text)

# ── Output ────────────────────────────────────────────
print(f"📊 Suitability Score : {result.suitability_score}/100")
print(f"🏷️  Verdict           : {result.suitability_verdict}")
print(f"\n✅ Matched Skills    : {', '.join(result.matched_skills)}")
print(f"❌ Missing Skills    : {', '.join(result.missing_skills)}")
print(f"📚 Skills to Add     : {', '.join(result.skills_to_add)}")
print(f"\n📝 Summary           : {result.summary}")

"""
## 📁 Final Project Structure

cv_rag/
├── data/
│   ├── cv.pdf
│   └── jd.txt
├── chroma_db/          ← auto-created by ChromaDB
├── parser.py
├── chunker.py
├── embedder.py
├── retriever.py
├── output_schema.py
├── prompt.py
├── chain.py
└── main.py
"""