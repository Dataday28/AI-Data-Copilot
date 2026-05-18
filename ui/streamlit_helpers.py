from sqlalchemy import text

from database.connection import get_engine
from agents.analyst_agent import analyze_result
from agents.chart_selector_agent import select_chart
from tools.chart_tool import create_chart


def get_value(state, key, default=None):
    if isinstance(state, dict):
        return state.get(key, default)

    return getattr(state, key, default)


def set_value(state, key, value):
    if isinstance(state, dict):
        state[key] = value
    else:
        setattr(state, key, value)


def execute_approved_sql(state):
    sql = get_value(state, "sql")
    question = get_value(state, "question")

    engine = get_engine()

    with engine.connect() as conn:
        result = conn.execute(text(sql))
        
        # Verificar si hay columnas
        if not result.returns_rows:
            conn.commit()
            set_value(state, "analysis", "La consulta se ejecutó correctamente pero no devolvió filas.")
            set_value(state, "should_visualize", False)
            set_value(state, "chart_type", "none")
            set_value(state, "chart_reason", "No hay datos para visualizar")
            set_value(state, "chart_path", None)
            set_value(state, "x_column", None)
            set_value(state, "y_column", None)
            set_value(state, "color_column", None)
            set_value(state, "result", [])
            set_value(state, "result_columns", [])

            return state
        
        rows = result.fetchall()
        columns = list(result.keys())

    data = [dict(zip(columns, row)) for row in rows]

    set_value(state, "result", data)
    set_value(state, "result_columns", columns)

    if data:
        analysis = analyze_result(
            question=question,
            sql=sql,
            result=data
        )

        analysis_text = (
            f"{analysis.summary}\n\n"
            f"Hallazgos:\n"
            + "\n".join(f"- {item}" for item in analysis.key_findings)
            + f"\n\nRecomendación:\n{analysis.recommendation}"
        )

        set_value(state, "analysis", analysis_text)

        selection = select_chart(
            question=question,
            columns=columns,
            sample_rows=data
        )

        set_value(state, "should_visualize", selection.should_visualize)
        set_value(state, "chart_type", selection.chart_type)
        set_value(state, "chart_reason", selection.reason)
        set_value(state, "x_column", selection.x_column)
        set_value(state, "y_column", selection.y_column)
        set_value(state, "color_column", selection.color_column)

        if selection.should_visualize and selection.chart_type not in ["none", "table"]:
            chart_path = create_chart(
                data=data,
                chart_type=selection.chart_type,
                title=question,
                x_column=selection.x_column,
                y_column=selection.y_column,
                color_column=selection.color_column
            )

            set_value(state, "chart_path", chart_path)

    return state