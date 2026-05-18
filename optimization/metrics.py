import re

from agents.sql_validator import validate_sql


def normalize_sql(sql: str) -> str:
    return re.sub(r"\s+", " ", sql.upper()).strip()


def sql_metric(example, prediction, trace=None):
    sql = getattr(prediction, "sql", "")

    if not sql:
        return 0.0

    score = 0.0
    sql_norm = normalize_sql(sql)

    validation = validate_sql(sql)

    if validation.is_valid:
        score += 0.25
    elif example.should_execute is False:
        score += 0.25

    for table in example.expected_tables:
        if table.upper() in sql_norm:
            score += 0.20 / max(len(example.expected_tables), 1)

    for column in example.expected_columns:
        if column.upper() in sql_norm:
            score += 0.20 / max(len(example.expected_columns), 1)

    for clause in example.must_include:
        if clause.upper() in sql_norm:
            score += 0.20 / max(len(example.must_include), 1)

    forbidden_found = any(
        keyword.upper() in sql_norm
        for keyword in example.forbidden_keywords
    )

    if not forbidden_found:
        score += 0.15

    return min(score, 1.0)