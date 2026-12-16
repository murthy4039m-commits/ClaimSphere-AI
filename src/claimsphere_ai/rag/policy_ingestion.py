from uuid import uuid5, NAMESPACE_URL

from claimsphere_ai.rag.document_loader import load_policy_pdf
from claimsphere_ai.rag.vector_store import get_vector_store

import time
from uuid import uuid5, NAMESPACE_URL

def ingest_policy_pdf(
    pdf_path: str,
    namespace: str = "",
) -> int:

    documents = load_policy_pdf(pdf_path)

    if not documents:
        raise ValueError("No readable text found in the policy PDF.")

    ids = [
        str(
            uuid5(
                NAMESPACE_URL,
                (
                    f"{doc.metadata['uin']}:"
                    f"{doc.metadata['source']}:"
                    f"{doc.metadata['page']}:"
                    f"{doc.metadata['chunk_index']}:"
                ),
            )
        )
        for doc in documents
    ]

    vector_store = get_vector_store(namespace=namespace)

    index = vector_store.index

    response = index.fetch(
        ids=ids,
        namespace=namespace,
    )

    existing_ids = set(response.vectors.keys())

    pending_documents = []
    pending_ids = []

    for doc, vector_id in zip(documents, ids):
        if vector_id not in existing_ids:
            pending_documents.append(doc)
            pending_ids.append(vector_id)

    print(f"Total chunks: {len(documents)}")
    print(f"Already uploaded: {len(existing_ids)}")
    print(f"Remaining: {len(pending_documents)}")

    batch_size = 20

    for start in range(0, len(pending_documents), batch_size):
        end = min(start + batch_size, len(pending_documents))

        vector_store.add_documents(
            pending_documents[start:end],
            ids=pending_ids[start:end],
        )

        print(f"Ingested {end}/{len(pending_documents)} remaining chunks")
        if end < len(pending_documents):
            print("Waiting 65 seconds to respect Gemini embedding rate limits...")
            time.sleep(65)
    print("Policy ingestion completed.")

    return len(documents)