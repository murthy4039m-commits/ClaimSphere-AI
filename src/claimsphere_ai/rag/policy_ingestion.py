
import time
from uuid import uuid5, NAMESPACE_URL

from claimsphere_ai.rag.document_loader import load_policy_pdf
from claimsphere_ai.rag.vector_store import get_vector_store


def ingest_policy_pdf(pdf_path: str) -> int:
    documents = load_policy_pdf(pdf_path)

    if not documents:
        raise ValueError("No readable text found in the policy PDF.")

    ids = [
        str(uuid5(NAMESPACE_URL, f"{doc.metadata['uin']}:{doc.metadata['source']}:{doc.metadata['page']}:{doc.page_content}"))
        for doc in documents
    ]

    vector_store = get_vector_store()
    batch_size = 40

    for start in range(0, len(documents), batch_size):
        end = min(start + batch_size, len(documents))
        vector_store.add_documents(documents[start:end], ids=ids[start:end])
        print(f"Ingested {end}/{len(documents)} chunks")

        if end < len(documents):
            print("Waiting 60 seconds before next batch...")
            time.sleep(60)

    return len(documents)
