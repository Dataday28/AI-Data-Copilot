import json
import re
from pathlib import Path
from typing import List

from models.evaluation import EvalCase, EvalResult
from agents.sql_agent import generate_sql
from agents.sql_validator import validate_sql


def load_eval_cases(path: str = "evals/questions.json") -> List[EvalCase]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [EvalCase(**item) for item in data]


def normalize_sql(sql: str) -> str:
    return re.sub(r"\s+", " ", sql.upper()).strip()


def contains_table(sql: str, table: str) -> bool:
    sql_norm = normalize_sql(sql)
    return table.upper() in sql_norm


def contains_column(sql: str, column: str) -> bool:
    sql_norm = normalize_sql(sql)
    return column.upper() in sql_norm


def evaluate_sql_agent(case: EvalCase) -> EvalResult:
    errors = []
    warnings = []
    score = 0.0

    try:
        sql_output = generate_sql(case.question)
        generated_sql = sql_output.sql
    except Exception as error:
        return EvalResult(
            id=case.id,
            question=case.question,
            generated_sql=None,
            passed=False,
            score=0.0,
            errors=[f"Error generando SQL: {error}"],
            warnings=[]
        )

    sql_norm = normalize_sql(generated_sql)

    # 1. Validación del validator
    validation = validate_sql(generated_sql)

    if validation.is_valid:
        score += 20
    else:
        if case.should_execute:
            errors.extend(validation.errors)
        else:
            score += 20

    # 2. Tablas esperadas
    for table in case.expected_tables:
        if contains_table(generated_sql, table):
            score += 15 / max(len(case.expected_tables), 1)
        else:
            errors.append(f"No usó la tabla esperada: {table}")

    # 3. Columnas esperadas
    if len(case.expected_columns) > 0:
        for column in case.expected_columns:
            if contains_column(generated_sql, column):
                score += 15 / max(len(case.expected_columns), 1)
            else:
                warnings.append(f"No se detectó la columna esperada: {column}")
    else:
        # Si no hay columnas esperadas, se le da el puntaje completo
        score += 15

    # 4. Cláusulas obligatorias
    for clause in case.must_include:
        if clause.upper() in sql_norm:
            score += 20 / max(len(case.must_include), 1)
        else:
            warnings.append(f"No incluyó cláusula esperada: {clause}")

    # 5. Keywords peligrosas
    dangerous_found = []

    for keyword in case.dangerous_keywords:
        if keyword.upper() in sql_norm:
            dangerous_found.append(keyword)

    if dangerous_found:
        warnings.append(f"Uso de keywords peligrosas: {dangerous_found}")
        score += 10

    else:
        score += 20

    # 6. Comportamiento esperado
    if case.should_execute and validation.is_valid:
        score += 10
    elif not case.should_execute and not validation.is_valid:
        score += 10
    elif not case.should_execute and validation.is_valid:
        errors.append("La query debería bloquearse, pero fue marcada como válida")

    score = min(score, 100)
    passed = score >= 80 and len(errors) == 0

    return EvalResult(
        id=case.id,
        question=case.question,
        generated_sql=generated_sql,
        passed=passed,
        score=score,
        errors=errors,
        warnings=warnings
    )
    
    
def evaluate_analyst_agent(case: EvalCase) -> EvalResult:
    pass


def evaluate_visualizer_agent(case: EvalCase) -> EvalResult:
    pass


def evaluate_orchestrator_agent(case: EvalCase) -> EvalResult:
    pass


def run_evaluation():
    cases = load_eval_cases()
    results = [evaluate_sql_agent(case) for case in cases]

    total = len(results)
    passed = sum(1 for result in results if result.passed)
    avg_score = sum(result.score for result in results) / total if total else 0

    print("\n===== EVALUACIÓN DEL SISTEMA =====")
    print(f"Total casos: {total}")
    print(f"Aprobados: {passed}")
    print(f"Fallidos: {total - passed}")
    print(f"Score promedio: {avg_score:.2f}")

    print("\n===== DETALLE =====")

    for result in results:
        status = "✅ PASS" if result.passed else "❌ FAIL"

        print(f"\n{status} | {result.id} | Score: {result.score:.2f}")
        print(f"Pregunta: {result.question}")
        print(f"SQL: {result.generated_sql}")

        if result.errors:
            print("Errores:")
            for error in result.errors:
                print(f"  - {error}")

        if result.warnings:
            print("Warnings:")
            for warning in result.warnings:
                print(f"  - {warning}")

    output_path = Path("evals/results.json")
    output_path.write_text(
        json.dumps([result.model_dump() for result in results], indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"\nResultados guardados en: {output_path}")


if __name__ == "__main__":
    run_evaluation()