from database.schema_reader import get_database_schema


def get_schema_map():
    schema = get_database_schema()

    tables = {}

    for table in schema["tables"]:
        tables[table["table_name"]] = {
            "columns": [col["name"] for col in table["columns"]]
        }

    return tables