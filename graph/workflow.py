from langgraph.graph import StateGraph, END

from models.state import AgentState
from graph.nodes import (
    rag_node,
    sql_node,
    validator_node,
    executor_node,
    analyst_node,
    visualization_node,
    approval_node,
    should_continue,
    after_approval
)


def build_workflow():
    graph = StateGraph(AgentState)

    graph.add_node("rag", rag_node)
    graph.add_node("sql", sql_node)
    graph.add_node("validator", validator_node)
    graph.add_node("approval", approval_node)
    graph.add_node("executor", executor_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("visualization", visualization_node)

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
            "approval": "approval",
            "end_error": END
        }
    )
    
    graph.add_conditional_edges(
        "approval",
        after_approval,
        {
            "execute": "executor",
            "end_cancelled": END
        }
    )

    graph.add_edge("executor", "analyst")
    graph.add_edge("analyst", "visualization")
    graph.add_conditional_edges(
        "visualization",
        lambda state: "end_error" if not state.chart_path else END,
        {
            "end_error": END,
            "end": END
        }
    )

    return graph.compile()