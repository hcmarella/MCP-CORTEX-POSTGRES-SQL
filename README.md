# MCP-CORTEX-POSTGRES-SQL

A simple MCP-style NLP query router that decides whether a natural language request should run against a Postgres database or a Snowflake account.

## What this includes

- `run_agent.py` — entry point for the host agent
- `mcp_agent/host.py` — host layer for CLI interaction
- `mcp_agent/client.py` — client layer that forwards queries
- `mcp_agent/router.py` — router that chooses Postgres or Snowflake
- `mcp_agent/nlp_parser.py` — simple NLP-to-SQL parser
- `mcp_agent/sources/postgres_server.py` — Postgres connector
- `mcp_agent/sources/snowflake_server.py` — Snowflake connector
- `.env.example` — configuration template for database credentials

## Setup

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\scripts\activate
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and set your database credentials.

3. For Postgres on your other Mac system, set `PG_HOST` to the Docker host IP or hostname reachable from this machine.

4. If you know the table names, update `PG_TABLES` and `SNOWFLAKE_TABLES` in `.env`.

## Run the agent

```powershell
python run_agent.py
```

Or execute a single query:

```powershell
python run_agent.py --query "Get users from postgres"
```

Check Snowflake connectivity:

```powershell
python run_agent.py --check-snowflake
```

Check Postgres connectivity:

```powershell
python run_agent.py --check-postgres
```

## Example queries

- `Get users from postgres`
- `Show sales from snowflake`
- `Fetch orders where status = 'completed'`
- `List customers from snowflake`
- `Show warehouses from snowflake`
- `What warehouses in snowflake`
- `Create table users in snowflake with columns id int, name string, created_at timestamp`

## Notes

- This is a simple router for demonstration and learning.
- It uses keyword matching and table hints to choose the right backend.
- Later you can extend `mcp_agent/nlp_parser.py` to use a more advanced NLP model or RAG.
