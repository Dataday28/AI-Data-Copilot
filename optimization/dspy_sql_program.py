# app/optimization/dspy_sql_program.py

import dspy


class GenerateSQL(dspy.Signature):
    """Generate a safe SQL query from a user question and database context."""

    question = dspy.InputField()
    context = dspy.InputField()
    dialect = dspy.InputField()

    sql = dspy.OutputField()
    explanation = dspy.OutputField()


class SQLProgram(dspy.Module):
    def __init__(self):
        super().__init__()
        self.generate = dspy.Predict(GenerateSQL)

    def forward(self, question: str, context: str, dialect: str):
        return self.generate(
            question=question,
            context=context,
            dialect=dialect
        )