from sqlalchemy import inspect
from sqlalchemy.engine import Engine
from database.connection import get_engine


def get_database_schema(engine: Engine | None = None) -> dict:
    """
    Lee el esquema de la base de datos actual:
    - tablas
    - columnas
    - tipos
    - primary keys
    - foreign keys
    """

    engine = engine or get_engine()
    inspector = inspect(engine)

    schema = {
        "database_type": engine.dialect.name,
        "tables": []
    }

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        primary_keys = inspector.get_pk_constraint(table_name)
        foreign_keys = inspector.get_foreign_keys(table_name)

        table_info = {
            "table_name": table_name,
            "columns": [],
            "primary_keys": primary_keys.get("constrained_columns", []),
            "foreign_keys": []
        }

        for column in columns:
            table_info["columns"].append({
                "name": column["name"],
                "type": str(column["type"]),
                "nullable": column["nullable"],
                "default": str(column["default"]) if column["default"] is not None else None,
                "primary_key": column["name"] in table_info["primary_keys"]
            })

        for fk in foreign_keys:
            table_info["foreign_keys"].append({
                "columns": fk.get("constrained_columns", []),
                "referred_table": fk.get("referred_table"),
                "referred_columns": fk.get("referred_columns", [])
            })

        schema["tables"].append(table_info)

    return schema


def schema_to_markdown(schema: dict) -> str:
    """
    Convierte el esquema a Markdown para usarlo en RAG.
    """

    lines = []

    lines.append(f"# Database Schema")
    lines.append("")
    lines.append(f"Database type: `{schema['database_type']}`")
    lines.append("")

    for table in schema["tables"]:
        lines.append(f"## Table: `{table['table_name']}`")
        lines.append("")

        lines.append("### Columns")
        lines.append("")
        lines.append("| Column | Type | Nullable | Primary Key | Default |")
        lines.append("|---|---|---|---|---|")

        for column in table["columns"]:
            lines.append(
                f"| `{column['name']}` "
                f"| `{column['type']}` "
                f"| {column['nullable']} "
                f"| {column['primary_key']} "
                f"| {column['default']} |"
            )

        lines.append("")

        if table["primary_keys"]:
            lines.append("### Primary Keys")
            lines.append("")
            for pk in table["primary_keys"]:
                lines.append(f"- `{pk}`")
            lines.append("")

        if table["foreign_keys"]:
            lines.append("### Foreign Keys")
            lines.append("")
            for fk in table["foreign_keys"]:
                columns = ", ".join(f"`{col}`" for col in fk["columns"])
                ref_columns = ", ".join(f"`{col}`" for col in fk["referred_columns"])

                lines.append(
                    f"- {columns} → `{fk['referred_table']}`({ref_columns})"
                )
            lines.append("")

    return "\n".join(lines)


def save_schema_markdown(output_path: str = "data/schema.md") -> str:
    """
    Lee el esquema actual y lo guarda como archivo Markdown.
    """

    schema = get_database_schema()
    markdown = schema_to_markdown(schema)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(markdown)

    return output_path