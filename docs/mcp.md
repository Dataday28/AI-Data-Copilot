# MCP Integration

The project exposes AI Data Copilot capabilities through MCP tools.

## Available Tools

### get_schema
Returns the current database schema.

### rag_search
Retrieves relevant database context.

### sql_generate
Generates SQL from natural language.

### sql_validate
Validates SQL queries.

### execute_safe_sql
Executes validated SQL queries safely.

## Security

- Only SELECT queries are allowed.
- Dangerous SQL operations are blocked.
- All queries pass through validation.
- Logs are generated for every tool execution.