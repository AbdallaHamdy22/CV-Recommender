# parser.py
import os
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader


class CVParser:
    """
    Parses a single CV file (PDF or DOCX) into plain text.
    One instance = one CV file.
    """

    SUPPORTED_FORMATS = {".pdf", ".docx"}

    def __init__(self, file_path: str):
        # Validate existence up front — fail early with a clear message
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"CV file not found: {file_path}")

        self.file_path = file_path
        self.ext = os.path.splitext(file_path)[-1].lower()

        if self.ext not in self.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format: {self.ext}. Use PDF or DOCX.")

        # Only instantiate the loader we actually need
        self._loader = self._get_loader()

    def _get_loader(self) -> PyPDFLoader | Docx2txtLoader:
        """Private method — picks the right loader based on extension."""
        if self.ext == ".pdf":
            return PyPDFLoader(self.file_path)
        else:
            return Docx2txtLoader(self.file_path)

    def parse(self) -> str:
        """
        Single public method — loads and joins all pages into one string.
        Works for both PDF and DOCX since both loaders return
        a list of Document objects with a page_content field.
        """
        docs = self._loader.load()
        return "\n".join(
            doc.page_content for doc in docs if doc.page_content.strip()
        )


class JDParser:
    """
    Parses a Job Description from either a .txt file or a raw string.
    Kept separate from CVParser — different responsibility.
    """

    def parse(self, source: str) -> str:
        """
        Auto-detects if source is a file path or raw pasted text.
        """
        if os.path.isfile(source):
            with open(source, "r", encoding="utf-8") as f:
                return f.read().strip()
        return source.strip()