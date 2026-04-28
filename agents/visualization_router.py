from typing import Literal
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import settings


class VisualizationDecision(BaseModel):
    should_visualize: bool = Field(description="Whether the user wants or needs a chart")
    chart_type: Literal["bar", "line", "pie", "none"] = Field(description="Best chart type")


llm = ChatOpenAI(
    base_url=settings.llm_base_url,
    api_key=settings.llm_api_key,
    model=settings.llm_model,
    temperature=0
)


def decide_visualization(question: str, columns: list[str], result: list[dict]) -> VisualizationDecision:
    prompt = ChatPromptTemplate.from_template(
        """
            You decide if a chart is useful for this data question.

            Rules:
            - If user asks "grafica", "visualiza", "chart", "plot", "tendencia", return should_visualize true
            - Use line for time trends
            - Use bar for categories
            - Use pie only for proportions with few categories
            - If data has fewer than 2 rows, return false

            Question:
            {question}

            Columns:
            {columns}

            Sample result:
            {result}

            Respond ONLY in JSON:
            {{
            "should_visualize": true,
            "chart_type": "bar | line | pie | none"
            }}
        """
    )

    chain = prompt | llm.with_structured_output(VisualizationDecision)

    return chain.invoke({
        "question": question,
        "columns": columns,
        "result": result[:10]
    })