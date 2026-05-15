from pydantic import BaseModel, Field
from typing import List, Dict

class QueryContext(BaseModel):
    """Contexto completo de la consulta para el reporte."""
    user_question: str
    sql_query: str
    query_results: List[Dict]
    column_names: List[str]
    analysis_text: str                 
    recommendations: List[str]
    chart_data: Dict = Field(default_factory=dict) 



class ReportResult(BaseModel):
    html_path: str
    pdf_path: str | None
    charts_generated: int
    sections: List[str]
    generated_at: str