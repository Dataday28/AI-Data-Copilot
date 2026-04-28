from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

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

Your task is to generate a SAFE and VALID SQL query.

Rules:
- ALWAYS use LIMIT 100 unless user specifies otherwise
- ONLY use tables and columns from the provided context
- If unsure, return a safe query with explanation

Context:
{context}

User Question:
{question}

Respond ONLY in JSON with this format:
{{
  "sql": "...",
  "explanation": "...",
  "risk": "low | medium | high"
}}
""")


def generate_sql(question: str, memory_context: str = "") -> SQLQueryOutput:
    context = retrieve_context(question)
    
    full_context = f"""
        {context}

        Conversation history:
        {memory_context}
    """

    chain = build_prompt() | llm.with_structured_output(SQLQueryOutput)

    result = chain.invoke({
        "context": full_context,
        "question": question
    })

    return result