from langchain_community.vectorstores import Chroma
from rag.embeddings import get_embeddings


def get_vector_store(persist_directory: str = "./chroma_db"):
    embeddings = get_embeddings()

    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings
    )

    return vectorstore