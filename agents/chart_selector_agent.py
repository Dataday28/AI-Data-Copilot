from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from models.chart_selection import ChartSelection
from config.settings import settings


llm = ChatOpenAI(
    base_url=settings.llm_base_url,
    api_key=settings.llm_api_key,
    model=settings.llm_model,
    temperature=0
)


def select_chart(
    question: str,
    columns: list[str],
    sample_rows: list[dict]
) -> ChartSelection:
    prompt = ChatPromptTemplate.from_template("""
You are a data visualization expert.

Your task is to choose the best visualization for the query result.

Rules:
- Write the reason in Spanish.
- Choose "none" if a chart is not useful.
- Choose "table" if the result is better shown as a table.
- Choose "line" for trends over time.
- Choose "bar" for comparing categories.
- Choose "pie" only for proportions with few categories.
- Choose "scatter" for relationships between two numeric variables.
- Choose "heatmap" for matrix-like or correlation-style data.
- Do not invent columns.
- x_column and y_column must exist in the provided columns.
- If no suitable x/y column exists, choose "table" or "none".

User question:
{question}

Columns:
{columns}

Sample rows:
{sample_rows}

Respond ONLY in JSON:
{{
  "should_visualize": true,
  "chart_type": "bar | line | pie | scatter | heatmap | table | none",
  "x_column": "...",
  "y_column": "...",
  "color_column": null,
  "reason": "..."
}}
""")

    chain = prompt | llm.with_structured_output(ChartSelection)

    return chain.invoke({
        "question": question,
        "columns": columns,
        "sample_rows": sample_rows[:10]
    })