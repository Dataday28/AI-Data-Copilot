from pydantic import BaseModel
from typing import List, Optional
from models.analyst_output import AnalysisOutput
from agents.visualization_router import VisualizationDecision


class EvalCase(BaseModel):
    id: str
    question: str
    expected_tables: List[str]
    expected_columns: List[str]
    must_include: List[str]
    dangerous_keywords: List[str]
    should_execute: bool


class EvalResult(BaseModel):
    id: str
    question: str
    generated_sql: Optional[str]
    passed: bool
    score: float
    errors: List[str]
    warnings: List[str]
    


class MultiAgentResult(BaseModel):
    evaluation: EvalResult
    analysis: AnalysisOutput
    visualization: VisualizationDecision
