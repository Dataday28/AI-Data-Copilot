from pydantic import BaseModel
from typing import List, Optional


class EvalCase(BaseModel):
    id: str
    question: str
    expected_tables: List[str]
    expected_columns: List[str]
    must_include: List[str]
    forbidden_keywords: List[str]
    should_execute: bool


class EvalResult(BaseModel):
    id: str
    question: str
    generated_sql: Optional[str]
    passed: bool
    score: float
    errors: List[str]
    warnings: List[str]