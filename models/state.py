from models.report import QueryContext
from models.report import ReportResult
from typing import Optional, Dict, Any, List
from pydantic import BaseModel


class AgentState(BaseModel):
    question: str

    context: Optional[str] = None

    sql: Optional[str] = None
    sql_explanation: Optional[str] = None

    validation: Optional[Dict[str, Any]] = None

    approved: Optional[bool] = None
    approved_report: Optional[bool] = None

    report_context: Optional[QueryContext] = None

    report_result: Optional[ReportResult] = None

    result: Optional[Any] = None
    result_columns: Optional[List[str]] = None

    analysis: Optional[str] = None
    recommendations: Optional[List[str]] = None

    should_visualize: bool = False
    chart_type: Optional[str] = None
    chart_path: Optional[str] = None
    
    chart_reason: str | None = None
    x_column: str | None = None
    y_column: str | None = None
    color_column: str | None = None
