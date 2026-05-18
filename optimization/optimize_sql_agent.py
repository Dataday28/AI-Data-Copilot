import json
from pathlib import Path

import dspy
from dspy.teleprompt import BootstrapFewShot

from optimization.dspy_config import configure_dspy
from optimization.dspy_sql_program import SQLProgram
from optimization.trainset import load_dspy_trainset
from optimization.metrics import sql_metric


def split_dataset(examples, train_ratio: float = 0.7):
    split_index = max(1, int(len(examples) * train_ratio))
    return examples[:split_index], examples[split_index:]


def evaluate_program(program, examples, label: str):
    scores = []

    print(f"\n===== {label} =====")

    for ex in examples:
        prediction = program(
            question=ex.question,
            context=ex.context,
            dialect=ex.dialect
        )

        score = sql_metric(ex, prediction)
        scores.append(score)

        print("\n-------------------------")
        print(f"Question: {ex.question}")
        print(f"SQL: {prediction.sql}")
        print(f"Score: {score:.2f}")

    avg = sum(scores) / len(scores) if scores else 0
    print(f"\nAverage score: {avg:.2f}")

    return avg


def main():
    configure_dspy()

    examples = load_dspy_trainset()

    trainset, devset = split_dataset(examples)

    base_program = SQLProgram()

    optimizer = BootstrapFewShot(
        metric=sql_metric,
        max_bootstrapped_demos=4,
        max_labeled_demos=4
    )

    print("\nEvaluando programa base...")
    base_score = evaluate_program(base_program, devset, "BASE PROGRAM")

    print("\nOptimizando programa...")
    optimized_program = optimizer.compile(
        student=base_program,
        trainset=trainset
    )

    print("\nEvaluando programa optimizado...")
    optimized_score = evaluate_program(
        optimized_program,
        devset,
        "OPTIMIZED PROGRAM"
    )

    output_dir = Path("outputs/dspy")
    output_dir.mkdir(parents=True, exist_ok=True)

    optimized_program.save(str(output_dir / "optimized_sql_program.json"))

    report = {
        "base_score": base_score,
        "optimized_score": optimized_score,
        "improvement": optimized_score - base_score,
        "train_size": len(trainset),
        "dev_size": len(devset)
    }

    Path("outputs/dspy/optimization_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n===== REPORTE FINAL =====")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()