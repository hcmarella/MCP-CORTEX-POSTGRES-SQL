import snowflake.connector
from snowflake.connector.cursor import SnowflakeCursor
from typing import Any, Dict, List


class SnowflakeServer:
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def _connect(self):
        connection_kwargs = {
            "user": self.config["user"],
            "password": self.config["password"],
            "account": self.config["account"],
            "warehouse": self.config["warehouse"],
            "role": self.config.get("role") or None,
        }
        if self.config.get("database"):
            connection_kwargs["database"] = self.config["database"]
        if self.config.get("schema"):
            connection_kwargs["schema"] = self.config["schema"]
        return snowflake.connector.connect(**connection_kwargs)

    def _ensure_session(self, cursor):
        if self.config.get("role"):
            cursor.execute(f"USE ROLE {self.config['role']}")
        if self.config.get("database"):
            cursor.execute(f"USE DATABASE {self.config['database']}")
            if self.config.get("schema"):
                cursor.execute(f"USE SCHEMA {self.config['schema']}")

    def _qualify_create_table(self, sql: str) -> str:
        if not sql.strip().upper().startswith("CREATE TABLE "):
            return sql

        if not self.config.get("database") or not self.config.get("schema"):
            return sql

        parts = sql.strip().split(None, 3)
        if len(parts) < 3:
            return sql

        table_name = parts[2]
        if "." in table_name or table_name.startswith("\""):
            return sql

        qualified_table = f"{self.config['database']}.{self.config['schema']}.{table_name}"
        return f"{parts[0]} {parts[1]} {qualified_table} {parts[3]}" if len(parts) == 4 else f"{parts[0]} {parts[1]} {qualified_table}"

    def execute_query(self, sql: str) -> List[Dict[str, Any]]:
        connection = self._connect()
        try:
            with connection.cursor(SnowflakeCursor) as cursor:
                self._ensure_session(cursor)
                cursor.execute(sql)
                columns = [col[0] for col in cursor.description] if cursor.description else []
                rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                return rows
        finally:
            connection.close()

    def execute_statement(self, sql: str) -> List[Dict[str, Any]]:
        connection = self._connect()
        try:
            with connection.cursor(SnowflakeCursor) as cursor:
                self._ensure_session(cursor)
                qualified_sql = self._qualify_create_table(sql)
                cursor.execute(qualified_sql)
                if cursor.description:
                    columns = [col[0] for col in cursor.description]
                    return [dict(zip(columns, row)) for row in cursor.fetchall()]
                return []
        finally:
            connection.close()

    def test_connection(self) -> bool:
        try:
            connection = snowflake.connector.connect(
                user=self.config["user"],
                password=self.config["password"],
                account=self.config["account"],
                warehouse=self.config["warehouse"],
                database=self.config["database"],
                schema=self.config["schema"],
                role=self.config.get("role") or None,
            )
            connection.close()
            return True
        except Exception:
            return False
