from rag.vector_store import get_vector_store


def get_retriever():
    vectorstore = get_vector_store()

    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 8}
    )


def retrieve_context(query: str) -> str:
    retriever = get_retriever()

    improved_query = f"""
        Find relevant database tables, columns, relationships, foreign keys, business rules and SQL examples for this question:

        {query}

        Focus on joins, filters, aggregations, date logic and metrics.
    """

    docs = retriever.invoke(improved_query)

    return "\n\n".join(doc.page_content for doc in docs)