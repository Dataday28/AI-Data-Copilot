from rag.vectore_store import get_vector_store


def get_retriever():
    vectorstore = get_vector_store()

    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )


def retrieve_context(query: str) -> str:
    retriever = get_retriever()

    improved_query = f"""
Busca tablas de base de datos relevantes para la siguiente pregunta:

{query}
"""

    docs = retriever.invoke(improved_query)

    context = "\n\n".join(doc.page_content for doc in docs)

    return context