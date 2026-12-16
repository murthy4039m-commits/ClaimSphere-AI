import os

from dotenv import load_dotenv
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore

from claimsphere_ai.rag.embeddings import get_document_embeddings

load_dotenv()

PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")


def get_pinecone_index():
    if not PINECONE_INDEX_NAME:
        raise ValueError("PINECONE_INDEX_NAME is missing from .env")

    api_key = os.getenv("PINECONE_API_KEY")
    if not api_key:
        raise ValueError("PINECONE_API_KEY is missing from .env")

    pc = Pinecone(api_key=api_key)
    return pc.Index(PINECONE_INDEX_NAME)


def get_vector_store(namespace: str | None = None):
    return PineconeVectorStore(
        index=get_pinecone_index(),
        embedding=get_document_embeddings(),
        namespace=namespace,
    )