from pydantic import BaseModel, Field
from typing import List


class AnalysisOutput(BaseModel):
    summary: str = Field(description="Short business-friendly summary of the query result")
    key_findings: List[str] = Field(description="Important insights found in the data")
    recommendation: str = Field(description="Useful recommendation based on the data")