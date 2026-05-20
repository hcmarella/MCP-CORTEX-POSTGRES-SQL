from typing import Any, Dict, Optional

from mcp_agent.config import config
from mcp_agent.nlp_parser import build_sql, parse_natural_language
from mcp_agent.sources.postgres_server import PostgresServer
from mcp_agent.sources.snowflake_server import SnowflakeServer


class DataRouter:
    def __init__(self):
        self.config = config
        self.postgres = PostgresServer(self.config.postgres)
        self.snowflake = SnowflakeServer(self.config.snowflake)
        self.table_map = self.config.source_tables

    def resolve_source(self, parsed: Dict[str, Optional[str]]) -> str:
        if parsed.get("source"):
            return parsed["source"]
        if parsed.get("system_query"):
            return "snowflake"
        table = parsed.get("table")
        if table:
            for source, tables in self.table_map.items():
                if table.lower() in [t.lower() for t in tables]:
                    return source
        raise ValueError("Could not determine whether the table belongs to Postgres or Snowflake.")

    def execute(self, text: str) -> Dict[str, Any]:
        parsed = parse_natural_language(text, self.table_map)
        sql = build_sql(parsed)
        source = self.resolve_source(parsed)
        backend = self.postgres if source == "postgres" else self.snowflake

        if parsed["intent"] == "query" or parsed.get("system_query"):
            rows = backend.execute_query(sql)
        else:
            rows = backend.execute_statement(sql)

        return {
            "source": source,
            "sql": sql,
            "rows": rows,
        }
