from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

EMBED_MODEL = None

def get_embeddings():
    global EMBED_MODEL
    if EMBED_MODEL is None:
        EMBED_MODEL = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )
    return EMBED_MODEL

def build_temp_vectorstore(docs: list[Document]):
    """Build an in-memory vectorstore from live fetched documents."""
    return Chroma.from_documents(
        documents=docs,
        embedding=get_embeddings()
    )

def retrieve(query: str, vectorstore, k: int = 3):
    return vectorstore.similarity_search(query, k=k)
