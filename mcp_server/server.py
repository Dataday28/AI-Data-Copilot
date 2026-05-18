from mcp.server.fastmcp import FastMCP

from mcp_server.tools import run_safe_query
from rag.retriever import retrieve_context
from agents.sql_agent import generate_sql
from agents.sql_validator import validate_sql
from database.schema_reader import get_database_schema

mcp = FastMCP("AI Data Copilot")


@mcp.tool()
def get_schema() -> dict:
    """Return the current database schema."""
    return get_database_schema()


@mcp.tool()
def rag_search(question: str) -> str:
    """Retrieve relevant database context for a natural language question."""
    return retrieve_context(question)


@mcp.tool()
def sql_generate(question: str) -> dict:
    """Generate SQL from a natural language question."""
    result = generate_sql(question)
    return result.model_dump()


@mcp.tool()
def sql_validate(sql: str) -> dict:
    """Validate a SQL query before execution."""
    
    result = validate_sql(sql)
    return result.model_dump()

@mcp.tool()
def execute_safe_sql(sql: str) -> dict:
    """
    Execute a validated safe SQL query.
    """

    return run_safe_query(sql)


if __name__ == "__main__":
    mcp.run()