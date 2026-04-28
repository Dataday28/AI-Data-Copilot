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
    memory_context = state.memory.get_context() if hasattr(state, "memory") else ""
    result = generate_sql(state.question, memory_context)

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
        
        if state.validation["risk"] == "high" or state.validation["risk"] == "medium":
            conn.commit()

        # 1. Verificar si hay columnas
        if result.returns_rows:
            rows = result.fetchall()
        else:
            rows = []

    state.result = rows
    return state


# 🧩 5. Analyst (simple por ahora)
def analyst_node(state: AgentState) -> AgentState:
    if not state.result:
        state.analysis = "No se encontraron resultados."
    else:
        state.analysis = f"Se obtuvieron {len(state.result)} registros."

    return state

# 🧩 6. Approval node
def approval_node(state: AgentState) -> AgentState:
    print("\n⚠️ Esta consulta es riesgosa:")
    print(state.sql)

    user_input = input("\n¿Deseas ejecutarla? (y/n): ").lower()

    state.approved = user_input == "y"

    return state


# 🧩 7. Conditional Edge
def should_continue(state: AgentState) -> str:
    validation = state.validation

    if not validation["is_valid"]:
        return "end_error"

    if validation["risk"] == "high" or validation["risk"] == "medium":
        return "approval"

    return "execute"


# 🧩 8. After Approval
def after_approval(state: AgentState) -> str:
    if state.approved:
        return "execute"
    
    return "end_cancelled"