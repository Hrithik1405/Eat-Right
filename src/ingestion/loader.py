from pathlib import Path
from langchain_community.document_loaders import PyMuPDFLoader


def load_menu_pdf(file_path: str):

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    loader = PyMuPDFLoader(str(pdf_path))

    documents = loader.load()

    return documents
