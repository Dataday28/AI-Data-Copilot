import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from models.analyst_output import AnalysisOutput
from config.settings import settings


llm = ChatOpenAI(
    base_url=settings.llm_base_url,
    api_key=settings.llm_api_key,
    model=settings.llm_model,
    temperature=0
)


def build_analysis_prompt():
    return ChatPromptTemplate.from_template(
        """
            You are a data analyst.

            Analyze the following query result and explain it in a clear, concise way.

            Rules:
            - Write in Spanish
            - Be concise
            - Focus on useful business insights
            - Do not invent data
            - If the result is empty, say that no data was found

            User question:
            {question}

            SQL:
            {sql}

            Query result:
            {result}

            Respond ONLY in JSON with this format:
            {{
            "summary": "...",
            "key_findings": ["...", "..."],
            "recommendation": "..."
            }}
        """
    )


def analyze_result(question: str, sql: str, result: list[dict]) -> AnalysisOutput:
    prompt = build_analysis_prompt()

    # Para no saturar el modelo si hay muchos registros
    sample_result = result[:20]

    chain = prompt | llm.with_structured_output(AnalysisOutput)

    return chain.invoke({
        "question": question,
        "sql": sql,
        "result": json.dumps(sample_result, ensure_ascii=False, default=str)
    })