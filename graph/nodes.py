from rag.retriever import retrieve_context
from agents.sql_agent import generate_sql
from agents.sql_validator import validate_sql
from database.connection import get_engine
from sqlalchemy import text

from models.state import AgentState


# 🧩 1. RAG
def rag_node(state: AgentState) -> AgentState:
    state.context = retrieve_context(state.question)
    return state


# 🧩 2. SQL Generator
def sql_node(state: AgentState) -> AgentState:
    result = generate_sql(state.question)

    state.sql = result.sql
    state.sql_explanation = result.explanation

    return state


# 🧩 3. Validator
def validator_node(state: AgentState) -> AgentState:
    validation = validate_sql(state.sql)

    state.validation = validation.dict()

    return state


# 🧩 4. Executor
def executor_node(state: AgentState) -> AgentState:
    engine = get_engine()

    with engine.connect() as conn:
        result = conn.execute(text(state.sql))
        rows = result.fetchall()

    state.result = rows
    return state


# 🧩 5. Analyst (simple por ahora)
def analyst_node(state: AgentState) -> AgentState:
    if not state.result:
        state.analysis = "No se encontraron resultados."
    else:
        state.analysis = f"Se obtuvieron {len(state.result)} registros."

    return state

def should_continue(state: AgentState) -> str:
    validation = state.validation

    if not validation["is_valid"]:
        return "end_error"

    if validation["risk"] == "high":
        return "requires_approval"

    return "execute"