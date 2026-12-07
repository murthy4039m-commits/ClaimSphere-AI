
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

PRIMARY_EMBEDDING_MODEL = "gemini-embedding-2"
FALLBACK_EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768


class GeminiEmbedding2Adapter:
    """LangChain-compatible adapter for Gemini Embedding 2."""

    def __init__(self):
        self.client = GoogleGenerativeAIEmbeddings(
            model=PRIMARY_EMBEDDING_MODEL,
            output_dimensionality=EMBEDDING_DIMENSIONS,
        )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        formatted_texts = [
            f"title: none | text: {text}" for text in texts
        ]
        return self.client.embed_documents(formatted_texts)

    def embed_query(self, text: str) -> list[float]:
        formatted_query = f"task: search result | query: {text}"
        return self.client.embed_query(formatted_query)


def get_document_embeddings():
    return GeminiEmbedding2Adapter()


def get_query_embeddings():
    return GeminiEmbedding2Adapter()


def get_fallback_document_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model=FALLBACK_EMBEDDING_MODEL,
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=EMBEDDING_DIMENSIONS,
    )


def get_fallback_query_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model=FALLBACK_EMBEDDING_MODEL,
        task_type="RETRIEVAL_QUERY",
        output_dimensionality=EMBEDDING_DIMENSIONS,
    )
