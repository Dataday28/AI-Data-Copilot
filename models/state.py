from typing import Optional, Dict, Any
from pydantic import BaseModel


class AgentState(BaseModel):
    question: str

    context: Optional[str] = None

    sql: Optional[str] = None
    sql_explanation: Optional[str] = None

    validation: Optional[Dict[str, Any]] = None

    approved: Optional[bool] = None

    result: Optional[Any] = None
    analysis: Optional[str] = None