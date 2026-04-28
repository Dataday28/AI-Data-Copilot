from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from rag.vectore_store import get_vector_store


def load_schema_file(path: str = "data/schema.md") -> str:
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def index_schema(path: str = "data/schema.md"):
    text = load_schema_file(path)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = splitter.split_text(text)

    documents = []

    for chunk in chunks:
        enriched_text = f"""
This is a database schema description.

{chunk}
"""
        documents.append(
            Document(
                page_content=enriched_text.strip(),
                metadata={"source": "schema"}
            )
        )

    vectorstore = get_vector_store()
    vectorstore.add_documents(documents)
    vectorstore.persist()

    return len(documents)