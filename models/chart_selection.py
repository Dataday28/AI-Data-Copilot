from pydantic import BaseModel, Field
from typing import Literal


class ChartSelection(BaseModel):
    should_visualize: bool = Field(description="Whether a visualization is useful")
    chart_type: Literal[
        "bar",
        "line",
        "pie",
        "scatter",
        "heatmap",
        "table",
        "none"
    ]
    x_column: str | None = None
    y_column: str | None = None
    color_column: str | None = None
    reason: str = Field(description="Reason why this chart type was selected")