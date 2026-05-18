from tools.report_tools import build_html_report
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from tools.report_tools import to_openai_tools, tools, process_tool_call, results_to_html_table
from models.report import QueryContext, ReportResult
import json
from datetime import datetime
from weasyprint import HTML
import os

SYSTEM_PROMPT = """Eres un agente generador de reportes ejecutivos de datos.

Tu flujo de trabajo es:
1. Extraer métricas clave de los resultados de la query.
2. Generar las gráficas más apropiadas para los datos (máximo 2).
3. Generar el resumen ejecutivo en lenguaje claro para stakeholders.
4. Ensamblar el reporte HTML completo con build_html_report.

Criterios para elegir gráficas:
- Series de tiempo → line chart
- Comparación entre categorías → bar chart (≤8 items) o horizontal_bar (>8)
- Proporciones o partes del todo → pie chart
- Ranking de pocos elementos → horizontal_bar

Siempre guarda el reporte en el output_path proporcionado.
No incluyas HTML completo, SQL, rutas de salida ni imágenes base64 en los argumentos de tus tools.
Esos datos se inyectan automáticamente por el sistema. Mantén tus respuestas breves y usa tools.
"""

REPORT_AGENT_MAX_TOKENS = 1200
MAX_AGENT_TURNS = 6


def generate_report(context: QueryContext, output_pathpdf: str = "reporte.pdf") -> ReportResult:
    """
    Genera un reporte HTML completo a partir del contexto de la query.

    Args:
        context:     Toda la información de la consulta y análisis previo.
        output_path: Ruta donde guardar el reporte HTML.

    Returns:
        ReportResult con las rutas y metadata del reporte generado.
    """
    client = ChatOpenAI(
        base_url="http://127.0.0.1:8085/v1",
        api_key="lm-studio",
        model="qwen/qwen3-vl-4b",
        max_tokens=REPORT_AGENT_MAX_TOKENS,
        temperature=0
    ).bind_tools(to_openai_tools(tools))

    # Preparar datos para el agente
    results_sample = context.query_results[:5]  # Solo muestra al LLM
    table_html = results_to_html_table(context.query_results, context.column_names)

    user_message = f"""
Genera un reporte ejecutivo completo con estos datos:

PREGUNTA DEL USUARIO: {context.user_question}
SQL EJECUTADO: {context.sql_query}
COLUMNAS: {context.column_names}
MUESTRA DE RESULTADOS (primeros 5 de {len(context.query_results)}):
{json.dumps(results_sample, default=str, indent=2)}
ANÁLISIS PREVIO: {context.analysis_text}
RECOMENDACIONES: {context.recommendations}
HTML DE TABLA: [disponible — usar directamente en build_html_report]

INSTRUCCIÓN:
- Usa tools para extraer métricas, generar hasta 2 gráficas y crear el resumen.
- Al final llama a build_html_report solo con title, summary, analysis y recommendations.
- No intentes copiar ni reconstruir table_html, sql_query, charts_b64 ni output_path; el sistema los agregará internamente.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_message)
    ]
    charts_generated = 0
    charts_b64: list[str] = []
    sections: list[str] = []
    latest_summary = ""
    report_built = False

    # ── Agentic loop ────────────────────────────────────────────────────────
    for _ in range(MAX_AGENT_TURNS):
        response = client.invoke(messages)
        messages.append(response)

        tool_calls = getattr(response, "tool_calls", []) or []
        if not tool_calls:
            break

        tool_results = []
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            tool_input = tool_call.get("args") or {}

            # Inyectar la tabla HTML real si el agente llama a build_html_report.
            if tool_name == "build_html_report":
                tool_input["table_html"] = table_html
                tool_input["charts_b64"] = charts_b64
                tool_input["sql_query"] = context.sql_query
                sections = ["Resumen Ejecutivo", "Visualizaciones",
                            "Análisis Detallado", "Recomendaciones", "Datos", "SQL"]

            result = process_tool_call(tool_name, tool_input, context)

            if tool_name == "generate_executive_summary":
                latest_summary = result
            elif tool_name == "build_html_report":
                report_built = True

            # Capturar gráficas generadas.
            if tool_name == "generate_chart":
                charts_b64.append(result)
                charts_generated += 1
                result = f"[Gráfica generada - base64 disponible ({len(result)} chars)]"

            tool_results.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                )
            )

        messages.extend(tool_results)
    else:
        messages.append(
            SystemMessage(
                content="Se alcanzó el máximo de turnos del agente; termina sin generar más texto."
            )
        )

    # Fallback determinista: garantiza que exista un HTML aunque el LLM no haga
    # la última llamada a build_html_report o se quede sin turnos.
    if not report_built:
        fallback_summary = latest_summary or context.analysis_text
        build_html_report(
            title=context.user_question,
            summary=fallback_summary,
            analysis=context.analysis_text,
            recommendations=context.recommendations,
            charts_b64=charts_b64,
            table_html=table_html,
            sql_query=context.sql_query,
        )
        sections = ["Resumen Ejecutivo", "Visualizaciones",
                    "Análisis Detallado", "Recomendaciones", "Datos", "SQL"]

    # HTML(output_path).write_pdf(output_pathpdf)

    return ReportResult(
        pdf_path=output_pathpdf,
        charts_generated=charts_generated,
        sections=sections,
        generated_at=datetime.now().isoformat()
    )