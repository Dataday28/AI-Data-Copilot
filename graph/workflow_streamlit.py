from langgraph.graph import StateGraph, END

from models.state import AgentState
from graph.nodes import (
    rag_node,
    sql_node,
    validator_node,
    executor_node,
    analyst_node,
    visualization_node,
)


def should_continue_streamlit(state: AgentState) -> str:
    validation = state.validation or {}

    is_valid = validation.get("is_valid", False)
    risk = validation.get("risk")
    requires_approval = validation.get("requires_approval", False)

    if not is_valid:
        return "end_error"

    if requires_approval or risk in ["high", "medium"]:
        return "requires_approval"

    return "execute"


def build_streamlit_workflow():
    graph = StateGraph(AgentState)

    graph.add_node("rag", rag_node)
    graph.add_node("sql", sql_node)
    graph.add_node("validator", validator_node)
    graph.add_node("executor", executor_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("visualization", visualization_node)

    graph.set_entry_point("rag")

    graph.add_edge("rag", "sql")
    graph.add_edge("sql", "validator")

    graph.add_conditional_edges(
        "validator",
        should_continue_streamlit,
        {
            "execute": "executor",
            "requires_approval": END,
            "end_error": END,
        },
    )

    graph.add_edge("executor", "analyst")
    graph.add_edge("analyst", "visualization")
    graph.add_edge("visualization", END)

    return graph.compile()