import typer
from rich.console import Console

from database.connection import test_connection
from database.schema_reader import get_database_schema, save_schema_markdown
from config.settings import settings

from rag.indexer import index_schema
from rag.retriever import retrieve_context

from agents.sql_agent import generate_sql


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
        count = index_schema()
        console.print(f"[green]Schema indexado correctamente[/green]")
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
        result = generate_sql(question)

        console.print("[cyan]Pregunta:[/cyan]")
        console.print(question)

        console.print("\n[green]SQL generado:[/green]")
        console.print(result.sql)

        console.print("\n[yellow]Explicación:[/yellow]")
        console.print(result.explanation)

        console.print(f"\n[red]Riesgo:[/red] {result.risk}")

    except Exception as error:
        console.print("[red]Error generando SQL[/red]")
        console.print(str(error))


if __name__ == "__main__":
    app()