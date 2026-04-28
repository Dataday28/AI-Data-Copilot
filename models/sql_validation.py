from pydantic import BaseModel
from typing import List, Literal


class SQLValidationResult(BaseModel):
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    risk: Literal["low", "medium", "high"]