from optimization.dspy_config import configure_dspy
from optimization.dspy_sql_program import SQLProgram
from optimization.trainset import load_dspy_trainset
from optimization.metrics import sql_metric
from rag.retriever import retrieve_context
from database.connection import get_engine


def evaluate_program(program, examples):
    scores = []

    for ex in examples:
        context = retrieve_context(ex.question)
        dialect = get_engine().dialect.name

        prediction = program(
            question=ex.question,
            context=context,
            dialect=dialect
        )

        score = sql_metric(ex, prediction)
        scores.append(score)

        print("\n==============================")
        print(f"Question: {ex.question}")
        print(f"SQL: {prediction.sql}")
        print(f"Score: {score:.2f}")

    avg = sum(scores) / len(scores) if scores else 0

    print("\n===== DSPy BASE EVAL =====")
    print(f"Total: {len(scores)}")
    print(f"Average score: {avg:.2f}")


def main():
    configure_dspy()

    examples = load_dspy_trainset()
    program = SQLProgram()

    evaluate_program(program, examples)


if __name__ == "__main__":
    main()