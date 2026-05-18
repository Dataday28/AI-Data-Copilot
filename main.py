import typer
from rich.console import Console
import traceback

from database.connection import test_connection
from database.schema_reader import get_database_schema, save_schema_markdown
from config.settings import settings

from rag.indexer import index_knowledge_base
from rag.retriever import retrieve_context

from agents.sql_agent import generate_sql
from agents.sql_validator import validate_sql
from graph.workflow import build_workflow
from models.state import AgentState

from evals.evaluate_sql import run_evaluation
from mcp_server import server

app = typer.Typer()
console = Console()

@app.command(name="demo")
def demo():
    """Ejemplo de comando simple"""
    console.print("[green]Hola desde el CLI de SQL Assistand![/green]")


@app.command(name="test-db")
def test_db():
    """Teste de la base de datos"""
    try:
        test_connection()
        console.print(f"[green]Conexión exitosa a {settings.db_type}[/green]")
    except Exception as error:
        console.print("[red]Error al conectar con la base de datos[/red]")
        console.print(str(error))


@app.command()
def schema_read():
    """Leer el esquema de la base de datos"""
    try:
        schema = get_database_schema()

        console.print(f"[green]Esquema leído correctamente[/green]")
        console.print(f"Motor: [cyan]{schema['database_type']}[/cyan]")
        console.print(f"Tablas encontradas: [yellow]{len(schema['tables'])}[/yellow]")

        for table in schema["tables"]:
            console.print(f"- {table['table_name']}")

    except Exception as error:
        console.print("[red]Error al leer el esquema[/red]")
        console.print(str(error))


@app.command()
def schema_export():
    """Exportar el esquema a Markdown"""
    try:
        path = save_schema_markdown()
        console.print(f"[green]Schema exportado correctamente en:[/green] {path}")

    except Exception as error:
        console.print("[red]Error al exportar schema[/red]")
        console.print(str(error))
        
@app.command()
def rag_index():
    try:
        count = index_knowledge_base()
        console.print(f"[green]Knowledge base indexada[/green]")
        console.print(f"Chunks creados: [yellow]{count}[/yellow]")
    except Exception as error:
        console.print("[red]Error indexando schema[/red]")
        console.print(str(error))
        
@app.command()
def rag_query(question: str):
    try:
        context = retrieve_context(question)

        console.print("[cyan]Contexto recuperado:[/cyan]\n")
        console.print(context)

    except Exception as error:
        console.print("[red]Error en retrieval[/red]")
        console.print(str(error))
        
@app.command()
def sql_generate(question: str):
    try:
        sql_result = generate_sql(question)
        validation = validate_sql(sql_result.sql)

        console.print("[cyan]Pregunta:[/cyan]")
        console.print(question)

        console.print("\n[green]SQL generado:[/green]")
        console.print(sql_result.sql)

        console.print("\n[yellow]Explicación:[/yellow]")
        console.print(sql_result.explanation)

        console.print(f"\n[red]Riesgo:[/red] {sql_result.risk}")

    except Exception as error:
        console.print("[red]Error generando SQL[/red]")
        console.print(str(error))
        
@app.command()
def sql_validate(query: str):
    result = validate_sql(query)

    console.print("[cyan]SQL:[/cyan]")
    console.print(query)

    console.print("\n[green]¿Válido?[/green]")
    console.print(result.is_valid)

    console.print("\n[yellow]Warnings:[/yellow]")
    for w in result.warnings:
        console.print(f"- {w}")

    console.print("\n[red]Errores:[/red]")
    for e in result.errors:
        console.print(f"- {e}")

    console.print(f"\n[bold]Riesgo:[/bold] {result.risk}")
    
    
    
@app.command()
def ask(question: str):
    try:
        workflow = build_workflow()

        state = AgentState(question=question)

        result = workflow.invoke(state)

        console.print("\n[cyan]Pregunta:[/cyan]")
        console.print(question)

        console.print("\n[green]SQL:[/green]")
        console.print(result["sql"])

        console.print("\n[yellow]Validación:[/yellow]")
        console.print(result["validation"])

        if result["result"]:
            console.print("\n[magenta]Resultados:[/magenta]")
            for row in result["result"][:10]:
                console.print(row)
            console.print(f"\n[magenta]Total de filas: {len(result['result'])})[/magenta]")
        else:
            console.print("\n[yellow]No se encontraron resultados.[/yellow]")
        
        if result.get("chart_path"):
            console.print("\n[green]Gráfica generada:[/green]")
            console.print(result["chart_path"])
        else:
            console.print("\n[yellow]No se generó gráfica.[/yellow]")
            
        if result.get("report_result"):
            console.print("\n[green]Reporte generado con éxito en:[/green]")
            console.print("reports")
        else:
            console.print("\n[yellow]No se generó reporte.[/yellow]")

        console.print("\n[blue]Análisis:[/blue]")
        console.print(result["analysis"])

    except Exception as error:
        console.print("[red]Error en pipeline[/red]")
        console.print(str(error))
        traceback.print_exc()
        
        
@app.command()
def evaluate():
    try:
        run_evaluation()
    except Exception as error:
        console.print("[red]Error evaluando el sistema[/red]")
        console.print(str(error))

if __name__ == "__main__":
    app()