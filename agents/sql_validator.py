import re
from models.sql_validation import SQLValidationResult
from database.schema_utils import get_schema_map


FORBIDDEN_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE"
]


def extract_tables(sql: str):
    return re.findall(r'FROM\s+(\w+)|JOIN\s+(\w+)', sql, re.IGNORECASE)


def extract_columns(sql: str):
    match = re.search(r"SELECT\s+(.*?)\s+FROM", sql, re.IGNORECASE)
    if not match:
        return []

    columns_part = match.group(1)
    columns = [col.strip() for col in columns_part.split(",")]
    return columns


def validate_sql(sql: str) -> SQLValidationResult:
    schema_map = get_schema_map()

    errors = []
    warnings = []
    risk = "low"

    sql_upper = sql.upper()

    # 🚨 1. Palabras prohibidas
    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in sql_upper:
            errors.append(f"Uso de {keyword} no permitido")
            risk = "high"

    # 🔍 2. Tablas
    tables_found = extract_tables(sql)

    flat_tables = [t for pair in tables_found for t in pair if t]

    for table in flat_tables:
        if table not in schema_map:
            errors.append(f"Tabla no existe: {table}")
            risk = "high"

    # 🔍 3. Columnas
    columns = extract_columns(sql)

    for col in columns:
        if col == "*":
            warnings.append("Uso de SELECT * no recomendado")
            risk = "medium"
            continue

        col_name = col.split(" ")[0]  # quitar alias

        if not any(col_name in table["columns"] for table in schema_map.values()):
            warnings.append(f"Columna posiblemente inválida: {col_name}")

    # ⚠️ 4. LIMIT
    if "LIMIT" not in sql_upper:
        warnings.append("Query sin LIMIT")
        risk = "medium"

    # Resultado final
    is_valid = len(errors) == 0

    return SQLValidationResult(
        is_valid=is_valid,
        errors=errors,
        warnings=warnings,
        risk=risk
    )