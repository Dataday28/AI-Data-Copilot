from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from database.connection import get_engine

from models.sql_output import SQLQueryOutput
from rag.retriever import retrieve_context

from dotenv import load_dotenv
import os

load_dotenv()


llm = ChatOpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
    model=os.getenv("LLM_MODEL"),
    temperature=0.1
)


def build_prompt():
    return ChatPromptTemplate.from_template("""
        You are an expert data analyst and SQL generator.

        Your task is to generate a SAFE, VALID and OPTIMIZED SQL query.

        Database dialect:
        {dialect}

        Important Rules:
        - Generate ONLY one SQL query.
        - ONLY use tables and columns from the provided context
        - Use table aliases for joins.
        - For aggregations, include all non-aggregated selected columns in GROUP BY.
        - For rankings, use ORDER BY and LIMIT.
        - For time-based questions, use the correct date functions for the database dialect.
        - For ambiguous questions, make a reasonable assumption and explain it.
        - ALWAYS use LIMIT 100 unless user specifies otherwise
        - Do not use SELECT *.
        - Do not wrap the SQL in markdown.

        Context:
        {context}
        
        Conversation history:
        {memory_context}

        User Question:
        {question}

        Respond ONLY in JSON with this format:
        {{
        "sql": "...",
        "explanation": "...",
        "risk": "low | medium | high"
        }}  
    """)
    
def get_database_dialect() -> str:
    engine = get_engine()
    return engine.dialect.name


def generate_sql(question: str, memory_context: str = "") -> SQLQueryOutput:
    context = retrieve_context(question)
    dialect = get_database_dialect()

    chain = build_prompt() | llm.with_structured_output(SQLQueryOutput)

    return chain.invoke({
        "context": context,
        "question": question,
        "memory_context": memory_context,
        "dialect": dialect
    })