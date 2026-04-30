from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from rag.vector_store import get_vector_store


def load_text_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def index_documents(paths: list[str]):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=150
    )

    documents = []

    for path in paths:
        text = load_text_file(path)
        chunks = splitter.split_text(text)

        for chunk in chunks:
            enriched_text = f"""
                This document contains database schema, business rules, SQL relationships or query examples.

                Source file: {path}

                {chunk}
            """
            documents.append(
                Document(
                    page_content=enriched_text.strip(),
                    metadata={"source": path}
                )
            )

    vectorstore = get_vector_store()
    vectorstore.add_documents(documents)
    vectorstore.persist()

    return len(documents)


def index_knowledge_base():
    paths = [
        "data/schema.md",
        "data/business_rules.md",
        "data/sql_examples.md"
    ]

    existing_paths = [path for path in paths if Path(path).exists()]

    return index_documents(existing_paths)