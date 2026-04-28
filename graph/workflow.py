from langgraph.graph import StateGraph, END

from models.state import AgentState
from graph.nodes import (
    rag_node,
    sql_node,
    validator_node,
    executor_node,
    analyst_node,
    should_continue
)


def build_workflow():
    graph = StateGraph(AgentState)

    graph.add_node("rag", rag_node)
    graph.add_node("sql", sql_node)
    graph.add_node("validator", validator_node)
    graph.add_node("executor", executor_node)
    graph.add_node("analyst", analyst_node)

    # flujo principal
    graph.set_entry_point("rag")

    graph.add_edge("rag", "sql")
    graph.add_edge("sql", "validator")

    # decisiones
    graph.add_conditional_edges(
        "validator",
        should_continue,
        {
            "execute": "executor",
            "requires_approval": END,  # luego metemos HITL
            "end_error": END
        }
    )

    graph.add_edge("executor", "analyst")
    graph.add_edge("analyst", END)

    return graph.compile()