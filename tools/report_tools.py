from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
import matplotlib.pyplot as plt
import base64
import io
import json
from datetime import datetime
from models.report import QueryContext

tools = [
    {
        "name": "generate_executive_summary",
        "description": "Genera un resumen ejecutivo narrativo de los resultados, sin tecnicismos.",
        "input_schema": {
            "type": "object",
            "properties": {
                "question": {"type": "string"},
                "analysis": {"type": "string"},
                "key_metrics": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Métricas clave a destacar (ej: 'Total ventas: $1.2M')."
                }
            },
            "required": ["question", "analysis", "key_metrics"]
        }
    },
    {
        "name": "generate_chart",
        "description": (
            "Genera una gráfica matplotlib apropiada para los datos. "
            "Elige el tipo según la naturaleza de los datos: "
            "bar para comparaciones, line para tendencias, pie para proporciones, "
            "scatter para correlaciones, heatmap para matrices."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "chart_type": {
                    "type": "string",
                    "enum": ["bar", "line", "pie", "scatter", "heatmap", "horizontal_bar"]
                },
                "title":  {"type": "string"},
                "x_label": {"type": "string"},
                "y_label": {"type": "string"},
                "data": {
                    "type": "object",
                    "description": "Datos de la gráfica: {labels: [...], values: [...]}."
                },
                "color_scheme": {
                    "type": "string",
                    "enum": ["blue", "green", "orange", "purple", "multicolor"],
                    "default": "blue"
                }
            },
            "required": ["chart_type", "title", "data"]
        }
    },
    {
        "name": "extract_key_metrics",
        "description": "Extrae las métricas más importantes de los resultados de la query.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query_results": {
                    "type": "array",
                    "items": {"type": "object"}
                },
                "column_names": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            "required": ["query_results", "column_names"]
        }
    },
    {
        "name": "build_html_report",
        "description": "Ensambla el reporte HTML final con todos los componentes generados.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title":        {"type": "string"},
                "summary":      {"type": "string"},
                "analysis":     {"type": "string"},
                "recommendations": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "charts_b64":   {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Gráficas en base64 PNG."
                },
                "table_html":   {"type": "string"},
                "sql_query":    {"type": "string"},
                "output_path":  {"type": "string"}
            },
            "required": ["title", "summary", "analysis", "recommendations", "output_path"]
        }
    }
]

load_dotenv()


llm = ChatOpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
    model=os.getenv("LLM_MODEL"),
    temperature=0.1
)

def to_openai_tools(tool_defs: list[dict]) -> list[dict]:
    """Convierte los tools declarados con input_schema al formato de OpenAI/LangChain."""
    return [
        {
            "type": "function",
            "function": {
                "name": tool["name"],
                "description": tool.get("description", ""),
                "parameters": tool.get("input_schema", {"type": "object", "properties": {}}),
            },
        }
        for tool in tool_defs
    ]


# ── Implementación de cada tool ──────────────────────────────────────────────

def generate_executive_summary(question: str, analysis: str, key_metrics: list[str]) -> str:
    """Genera un resumen ejecutivo con el LLM."""
    metrics_text = "\n".join(f"- {m}" for m in key_metrics)
    prompt = f"""Escribe un resumen ejecutivo de 2-3 párrafos para un reporte de negocios.

PREGUNTA ANALIZADA: {question}
MÉTRICAS CLAVE:
{metrics_text}
ANÁLISIS TÉCNICO:
{analysis}

El resumen debe:
- Empezar con el hallazgo más importante
- Ser comprensible para un CEO sin conocimientos técnicos
- Usar lenguaje directo y concreto con números específicos
- No mencionar SQL ni conceptos de bases de datos"""

    response = llm.invoke(prompt)
    return response.content if hasattr(response, "content") else str(response)


def generate_chart(
    chart_type: str,
    title: str,
    data: dict,
    x_label: str = "",
    y_label: str = "",
    color_scheme: str = "blue"
) -> str:
    """Genera una gráfica matplotlib y la retorna como base64 PNG."""
    color_map = {
        "blue":       "#3B82F6",
        "green":      "#10B981",
        "orange":     "#F59E0B",
        "purple":     "#8B5CF6",
        "multicolor": None,
    }
    color = color_map.get(color_scheme, "#3B82F6")

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#F8FAFC")

    labels = data.get("labels", [])
    values = data.get("values", [])

    if chart_type == "bar":
        colors = plt.cm.Blues([0.4 + 0.5 * i / max(len(values), 1) for i in range(len(values))]) \
                 if color_scheme == "multicolor" else [color] * len(values)
        bars = ax.bar(labels, values, color=colors, edgecolor="white", linewidth=0.5)
        ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9, color="#374151")

    elif chart_type == "horizontal_bar":
        ax.barh(labels, values, color=color or "#3B82F6")

    elif chart_type == "line":
        ax.plot(labels, values, color=color or "#3B82F6", marker="o",
                linewidth=2.5, markersize=6)
        ax.fill_between(range(len(labels)), values, alpha=0.1, color=color or "#3B82F6")

    elif chart_type == "pie":
        wedge_colors = plt.cm.tab10.colors[:len(labels)]
        ax.pie(values, labels=labels, colors=wedge_colors,
               autopct="%1.1f%%", startangle=90)

    elif chart_type == "scatter":
        x_vals = data.get("x", values)
        y_vals = data.get("y", values)
        ax.scatter(x_vals, y_vals, color=color or "#3B82F6", alpha=0.7, s=60)

    ax.set_title(title, fontsize=14, fontweight="bold", color="#111827", pad=15)
    if x_label:
        ax.set_xlabel(x_label, color="#6B7280", fontsize=10)
    if y_label:
        ax.set_ylabel(y_label, color="#6B7280", fontsize=10)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors="#6B7280")
    plt.tight_layout()

    buf = io.BytesIO()
    os.makedirs("reports", exist_ok=True)
    plt.savefig("reports/chart.png", format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def extract_key_metrics(query_results: list[dict], column_names: list[str]) -> str:
    """Extrae métricas clave de los resultados."""
    if not query_results:
        return json.dumps(["Sin resultados"])

    metrics = []
    total_rows = len(query_results)
    metrics.append(f"Total de registros: {total_rows:,}")

    # Detectar columnas numéricas y calcular stats
    for col in column_names:
        values = [
            row[col] for row in query_results
            if row.get(col) is not None and isinstance(row[col], (int, float))
        ]
        if values:
            metrics.append(f"{col} — Total: {sum(values):,.2f} | Promedio: {sum(values)/len(values):,.2f} | Máx: {max(values):,.2f}")

    return json.dumps(metrics)


def build_html_report(
    title: str,
    summary: str,
    analysis: str,
    recommendations: list[str],
    output_path: str,
    charts_b64: list[str] = None,
    table_html: str = "",
    sql_query: str = ""
) -> str:
    """Genera el archivo HTML del reporte."""
    os.makedirs("reports", exist_ok=True)
    charts_html = "".join(
        f'<div class="chart-container"><img src="reports/chart.png" alt="Chart"></div>'
        for c in (charts_b64 or [])
    )
    recs_html = "".join(
        f'<li class="rec-item"><span class="rec-icon">→</span>{r}</li>'
        for r in recommendations
    )
    sql_section = f"""
    <section class="sql-section">
      <h2>Query SQL Ejecutada</h2>
      <pre class="sql-code">{sql_query}</pre>
    </section>""" if sql_query else ""

    table_section = f"""
    <section>
      <h2>Datos</h2>
      {table_html}
    </section>""" if table_html else ""

    generated_at = datetime.now().strftime("%d/%m/%Y %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    :root {{
      --primary: #3B82F6; --primary-dark: #1D4ED8;
      --surface: #F8FAFC; --card: #FFFFFF;
      --text: #111827; --muted: #6B7280; --border: #E5E7EB;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', system-ui, sans-serif; background: var(--surface);
            color: var(--text); line-height: 1.6; }}
    header {{ background: linear-gradient(135deg, var(--primary-dark), var(--primary));
              color: white; padding: 2.5rem 3rem; }}
    header h1 {{ font-size: 1.8rem; font-weight: 700; }}
    header .meta {{ font-size: 0.85rem; opacity: 0.8; margin-top: 0.5rem; }}
    main {{ max-width: 1100px; margin: 0 auto; padding: 2rem 2rem; }}
    section {{ background: var(--card); border: 1px solid var(--border);
               border-radius: 12px; padding: 1.75rem 2rem; margin-bottom: 1.5rem;
               box-shadow: 0 1px 3px rgba(0,0,0,.06); }}
    h2 {{ font-size: 1.1rem; color: var(--primary-dark); font-weight: 600;
          margin-bottom: 1rem; padding-bottom: 0.5rem;
          border-bottom: 2px solid var(--border); }}
    .summary-text {{ font-size: 1rem; color: #374151; line-height: 1.8; }}
    .chart-container {{ margin: 1rem 0; border-radius: 8px; overflow: hidden; }}
    .chart-container img {{ width: 100%; height: auto; display: block; }}
    .rec-list {{ list-style: none; padding: 0; }}
    .rec-item {{ display: flex; gap: 0.75rem; padding: 0.6rem 0;
                 border-bottom: 1px solid var(--border); }}
    .rec-item:last-child {{ border: none; }}
    .rec-icon {{ color: var(--primary); font-weight: bold; flex-shrink: 0; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.875rem; }}
    th {{ background: var(--surface); color: var(--muted); font-weight: 600;
          text-align: left; padding: 0.6rem 0.8rem; border-bottom: 2px solid var(--border); }}
    td {{ padding: 0.55rem 0.8rem; border-bottom: 1px solid var(--border); }}
    tr:hover td {{ background: #F0F9FF; }}
    .sql-code {{ background: #1E293B; color: #94A3B8; padding: 1.25rem;
                 border-radius: 8px; font-size: 0.8rem; overflow-x: auto;
                 line-height: 1.6; white-space: pre-wrap; }}
    footer {{ text-align: center; color: var(--muted); font-size: 0.8rem; padding: 1.5rem; }}
  </style>
</head>
<body>
  <header>
    <h1>📊 {title}</h1>
    <div class="meta">Generado el {generated_at}</div>
  </header>
  <main>
    <section>
      <h2>Resumen Ejecutivo</h2>
      <p class="summary-text">{summary}</p>
    </section>

    <section>
      <h2>Visualizaciones</h2>
      <div class="chart-container"><img src="reports/chart.png" alt="Chart"></div>
    </section>

    <section>
      <h2>Análisis Detallado</h2>
      <p class="summary-text">{analysis}</p>
    </section>

    <section>
      <h2>Recomendaciones</h2>
      <ul class="rec-list">{recs_html}</ul>
    </section>

    {table_section}
    {sql_section}
  </main>
  <footer>Reporte generado automáticamente por el SQL Analysis Agent</footer>
</body>
</html>"""

    os.path(f"reports/{output_path}")
    
    with open(f"reports/{output_path}", "w", encoding="utf-8") as f:
        f.write(html)
    return f"Reporte guardado en: {output_path}"


def results_to_html_table(query_results: list[dict], column_names: list[str], max_rows: int = 50) -> str:
    """Convierte los resultados de la query a tabla HTML."""
    if not query_results:
        return "<p>Sin datos.</p>"

    rows_to_show = query_results[:max_rows]
    header = "".join(f"<th>{c}</th>" for c in column_names)
    body = "".join(
        "<tr>" + "".join(f"<td>{row.get(c, '')}</td>" for c in column_names) + "</tr>"
        for row in rows_to_show
    )
    note = f"<p><small>Mostrando {len(rows_to_show)} de {len(query_results)} registros.</small></p>" \
           if len(query_results) > max_rows else ""
    return f"<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>{note}"


def process_tool_call(tool_name: str, tool_input: dict, context: "QueryContext") -> str:
    """Router de tools."""
    if tool_name == "generate_executive_summary":
        return generate_executive_summary(
            tool_input["question"],
            tool_input["analysis"],
            tool_input.get("key_metrics", [])
        )
    elif tool_name == "generate_chart":
        return generate_chart(
            chart_type=tool_input["chart_type"],
            title=tool_input["title"],
            data=tool_input["data"],
            x_label=tool_input.get("x_label", ""),
            y_label=tool_input.get("y_label", ""),
            color_scheme=tool_input.get("color_scheme", "blue")
        )
    elif tool_name == "extract_key_metrics":
        return extract_key_metrics(
            tool_input.get("query_results", context.query_results),
            tool_input.get("column_names", context.column_names)
        )
    elif tool_name == "build_html_report":
        return build_html_report(
            title=tool_input["title"],
            summary=tool_input["summary"],
            analysis=tool_input["analysis"],
            recommendations=tool_input["recommendations"],
            output_path=tool_input["output_path"],
            charts_b64=tool_input.get("charts_b64", []),
            table_html=tool_input.get("table_html", ""),
            sql_query=tool_input.get("sql_query", "")
        )
    return "Tool no reconocida."
