
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import CHROMA_DIR, COLLECTION_NAME


def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )


def get_vector_store():
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
        embedding_function=get_embeddings()
    )


def index_chunks(chunks):
    store = get_vector_store()

    ids = [
        chunk.metadata["chunk_id"]
        for chunk in chunks
    ]

    store.add_documents(chunks, ids=ids)

    return store
