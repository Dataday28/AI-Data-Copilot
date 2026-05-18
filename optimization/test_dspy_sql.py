from optimization.dspy_config import configure_dspy
from optimization.dspy_sql_program import SQLProgram
from rag.retriever import retrieve_context
from database.connection import get_engine


def main():
    configure_dspy()

    program = SQLProgram()

    question = "¿Qué productos generan más ingresos?"
    context = retrieve_context(question)
    dialect = get_engine().dialect.name

    result = program(
        question=question,
        context=context,
        dialect=dialect
    )

    print("SQL:")
    print(result.sql)

    print("\nExplanation:")
    print(result.explanation)


if __name__ == "__main__":
    main()