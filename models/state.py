from typing import Optional, Dict, Any, List
from pydantic import BaseModel


class AgentState(BaseModel):
    question: str

    context: Optional[str] = None

    sql: Optional[str] = None
    sql_explanation: Optional[str] = None

    validation: Optional[Dict[str, Any]] = None

    approved: Optional[bool] = None

    result: Optional[Any] = None
    result_columns: Optional[List[str]] = None

    analysis: Optional[str] = None

    should_visualize: bool = False
    chart_type: Optional[str] = None
    chart_path: Optional[str] = None
    
    chart_reason: str | None = None
    x_column: str | None = None
    y_column: str | None = None
    color_column: str | None = None