from sqlalchemy import text

from database.connection import get_engine
from agents.sql_validator import validate_sql


def run_safe_query(sql: str):
    validation = validate_sql(sql)

    if not validation.is_valid:
        return {
            "success": False,
            "validation": validation.model_dump(),
            "error": "SQL validation failed"
        }

    engine = get_engine()

    with engine.connect() as conn:
        result = conn.execute(text(sql))

        rows = result.fetchall()
        columns = list(result.keys())

    return {
        "success": True,
        "validation": validation.model_dump(),
        "columns": columns,
        "rows": [dict(zip(columns, row)) for row in rows]
    }