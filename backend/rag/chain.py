import json
from pydantic import SecretStr
from langchain_core.runnables import RunnablePassthrough
from core.config import settings
from langchain_core.output_parsers import StrOutputParser
from rag.prompt import cv_analysis_prompt
from rag.output_schema import CVAnalysisResult

def load_llm():
    """
    Loads Mistral via Ollama.
    temperature=0 = deterministic, consistent output — important
    for structured JSON responses. We don't want creativity here.
    """
    if settings.LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model="llama-3.1-8b-instant",
            api_key=SecretStr(settings.GROQ_API_KEY),
            temperature=settings.MODEL_TEMPERATURE,
        )
    else:
        from langchain_ollama import OllamaLLM
        return OllamaLLM(
            model=settings.OLLAMA_MODEL,
            temperature=settings.MODEL_TEMPERATURE,
            format="json"
        )

def format_cv_chunks(docs) -> str:
    """
    Converts retrieved Document objects into a single readable string.
    The retriever returns a list of Documents — we join them with
    separators so the LLM sees clear boundaries between CV sections.
    """
    return "\n\n---\n\n".join(doc.page_content for doc in docs)

def build_chain(retriever):
    """
    Builds the full LCEL chain:

    job_description
        │
        ├──► retriever        (finds relevant CV chunks)
        │         │
        │         ▼
        ├──► format_cv_chunks (joins docs into string)
        │
        ▼
      prompt                  (fills cv_chunks + job_description)
        │
        ▼
      llm                     (Mistral generates JSON)
        │
        ▼
      StrOutputParser          (extracts raw string from LLM response)
    """
    llm = load_llm()

    chain = (
        {
            # retriever gets the job_description as query,
            # then format_cv_chunks converts results to string
            "cv_chunk": retriever | format_cv_chunks,

            # job_description passes through unchanged to the prompt
            "job_description": RunnablePassthrough()
        }
        | cv_analysis_prompt
        | llm
        | StrOutputParser()
    )
    
    return chain

def analyze(chain, job_description: str) -> CVAnalysisResult:
    """
    Runs the full chain and parses the output into a validated
    Pydantic object. If JSON parsing fails, raises clearly.
    """
    raw_output = chain.invoke(job_description)

    try:
        data = json.loads(raw_output)
        return CVAnalysisResult(**data)
    except json.JSONDecodeError:
        raise ValueError(
            f"LLM did not return valid JSON.\nRaw output was:\n{raw_output}"
        )