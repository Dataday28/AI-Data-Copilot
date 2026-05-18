import json
import dspy
from pathlib import Path

from rag.retriever import retrieve_context
from database.connection import get_engine


def load_dspy_trainset(path: str = "evals/questions.json"):
    data = json.loads(Path(path).read_text(encoding="utf-8"))

    examples = []
    dialect = get_engine().dialect.name

    for item in data:
        question = item["question"]
        context = retrieve_context(question)

        examples.append(
            dspy.Example(
                question=question,
                context=context,
                dialect=dialect,
                expected_tables=item.get("expected_tables", []),
                expected_columns=item.get("expected_columns", []),
                must_include=item.get("must_include", []),
                forbidden_keywords=item.get("forbidden_keywords", []),
                should_execute=item.get("should_execute", True)
            ).with_inputs("question", "context", "dialect")
        )

    return examples