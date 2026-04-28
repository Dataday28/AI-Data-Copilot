from pydantic import BaseModel, Field
from typing import Literal


class SQLQueryOutput(BaseModel):
    sql: str = Field(description="SQL query generated from the user question")
    explanation: str = Field(description="Explanation of the query")
    risk: Literal["low", "medium", "high"] = Field(
        description="Risk level of the query"
    )