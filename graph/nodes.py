from rag.retriever import retrieve_context
from database.connection import get_engine
from sqlalchemy import text

from utils.logger import log_event
from models.state import AgentState

from agents.sql_agent import generate_sql
from agents.sql_validator import validate_sql
from agents.analyst_agent import analyze_result
from agents.chart_selector_agent import select_chart

from tools.chart_tool import create_chart


# 🧩 1. RAG
def rag_node(state: AgentState) -> AgentState:
    state.context = retrieve_context(state.question)
    
    log_event("rag_context", {
        "question": state.question,
        "context": state.context
    })
    
    return state


# 🧩 2. SQL Generator
def sql_node(state: AgentState) -> AgentState:
    log_event("sql_generation_start", {"question": state.question})

    memory_context = state.memory.get_context() if hasattr(state, "memory") else ""
    result = generate_sql(state.question, memory_context)

    state.sql = result.sql
    state.sql_explanation = result.explanation
    
    log_event("sql_generation_result", {
        "question": state.question,
        "sql": result.sql,
        "explanation": result.explanation,
        "risk": result.risk
    })

    return state


# 🧩 3. Validator
def validator_node(state: AgentState) -> AgentState:
    validation = validate_sql(state.sql)

    state.validation = validation.dict()
    
    log_event("sql_validation", {
        "sql": state.sql,
        "is_valid": validation.is_valid,
        "warnings": validation.warnings,
        "errors": validation.errors,
        "risk": validation.risk
    })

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
            columns = list(result.keys())
        else:
            rows = []
            state.analysis = "La consulta se ejecutó correctamente pero no devolvió filas."
            state.should_visualize = False
            state.chart_type = "none"
            state.chart_reason = "No hay datos para visualizar"
            state.chart_path = None
            state.x_column = None
            state.y_column = None
            state.color_column = None
            state.result = []
            state.result_columns = []

            return state

    state.result = [dict(zip(columns, row)) for row in rows]
    state.result_columns = columns
    
    log_event("sql_execution", {
        "sql": state.sql,
        "rows_count": len(rows),
        "has_rows": result.returns_rows
    })
    
    return state


# 🧩 5. Analyst (simple por ahora)
def analyst_node(state: AgentState) -> AgentState:
    if not state.result:
        return state

    analysis = analyze_result(
        question=state.question,
        sql=state.sql,
        result=state.result
    )
    
    state.analysis = (
        f"{analysis.summary}\n\n"
        f"Hallazgos:\n"
        + "\n".join(f"- {item}" for item in analysis.key_findings)
        + f"\n\nRecomendación:\n{analysis.recommendation}"
    )

    log_event("sql_analysis", {
        "sql": state.sql,
        "summary": analysis.summary,
        "key_findings": analysis.key_findings,
        "recommendation": analysis.recommendation
    })

    return state


# def visualization_node(state: AgentState) -> AgentState:
#     if not state.result:
#         return state

#     decision = decide_visualization(
#         question=state.question,
#         columns=state.result_columns or [],
#         result=state.result
#     )

#     state.should_visualize = decision.should_visualize
#     state.chart_type = decision.chart_type

#     if not decision.should_visualize or decision.chart_type == "none":
#         return state

#     chart_path = create_chart(
#         data=state.result,
#         chart_type=decision.chart_type,
#         title=state.question
#     )

#     state.chart_path = chart_path

#     log_event("chart_generated", {
#         "sql": state.sql,
#         "chart_type": decision.chart_type,
#         "chart_path": chart_path
#     })

#     return state

def visualization_node(state: AgentState) -> AgentState:
    if not state.result:
        return state

    selection = select_chart(
        question=state.question,
        columns=state.result_columns or [],
        sample_rows=state.result
    )

    state.should_visualize = selection.should_visualize
    state.chart_type = selection.chart_type
    state.chart_reason = selection.reason
    state.x_column = selection.x_column
    state.y_column = selection.y_column
    state.color_column = selection.color_column

    if not selection.should_visualize:
        return state

    if selection.chart_type in ["none", "table"]:
        return state

    state.chart_path = create_chart(
        data=state.result,
        chart_type=selection.chart_type,
        title=state.question,
        x_column=selection.x_column,
        y_column=selection.y_column,
        color_column=selection.color_column
    )
    
    log_event("chart_generated", {
        "sql": state.sql,
        "chart_type": selection.chart_type,
        "x_column": selection.x_column,
        "y_column": selection.y_column,
        "color_column": selection.color_column,
        "chart_path": state.chart_path
    })

    return state


# 🧩 6. Approval node
def approval_node(state: AgentState) -> AgentState:
    print("\n⚠️ Esta consulta es riesgosa:")
    print(state.sql)

    user_input = input("\n¿Deseas ejecutarla? (y/n): ").lower()

    state.approved = user_input == "y"

    log_event("sql_approval", {
        "sql": state.sql,
        "approved": state.approved
    })

    return state


# 🧩 7. Conditional Edge
def should_continue(state: AgentState) -> str:
    validation = state.validation

    if not validation["is_valid"]:
        log_event("sql_validation_error", {
            "sql": state.sql,
            "errors": validation["errors"]
        })
        return "end_error"

    if validation["risk"] == "high" or validation["risk"] == "medium":
        log_event("sql_approval_needed", {
            "sql": state.sql,
            "risk": validation["risk"]
        })
        return "approval"
    
    log_event("sql_safe_to_execute", {
        "sql": state.sql,
        "risk": validation["risk"]
    })

    return "execute"


# 🧩 8. After Approval
def after_approval(state: AgentState) -> str:
    if state.approved:
        log_event("sql_approval_accepted", {
            "sql": state.sql
        })
        return "execute"
    
    log_event("sql_approval_rejected", {
        "sql": state.sql
    })
    
    return "end_cancelled"