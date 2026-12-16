
from pathlib import Path

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def load_policy_pdf(pdf_path: str) -> list[Document]:
    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"Policy PDF not found: {pdf_path}")

    reader = PdfReader(str(path))
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        if not page_text.strip():
            continue

        chunks = text_splitter.split_text(page_text)

        for chunk_index, chunk in enumerate(chunks):
            documents.append(
                Document(
                    page_content=chunk,
                    metadata={
                        "source": path.name,
                        "page": page_number,
                        "insurer_name": "SBI General Insurance Company Limited",
                        "policy_type": "standalone_own_damage",
                        "product_name": "Stand-Alone Motor Own Damage Cover for Private Car",
                        "uin": "IRDAN144RP0001V01201920",
                        "chunk_index": chunk_index,
                        "document_type": "policy_wording",
                    },
                )
            )

    return documents
