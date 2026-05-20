import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Any, Dict, List


class PostgresServer:
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def execute_query(self, sql: str) -> List[Dict[str, Any]]:
        connection = psycopg2.connect(
            host=self.config["host"],
            port=self.config["port"],
            dbname=self.config["database"],
            user=self.config["user"],
            password=self.config["password"],
        )
        try:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(sql)
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        finally:
            connection.close()

    def execute_statement(self, sql: str) -> List[Dict[str, Any]]:
        connection = psycopg2.connect(
            host=self.config["host"],
            port=self.config["port"],
            dbname=self.config["database"],
            user=self.config["user"],
            password=self.config["password"],
        )
        try:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(sql)
                if cursor.description:
                    rows = cursor.fetchall()
                    return [dict(row) for row in rows]
                return []
        finally:
            connection.commit()
            connection.close()

    def test_connection(self) -> bool:
        try:
            connection = psycopg2.connect(
                host=self.config["host"],
                port=self.config["port"],
                dbname=self.config["database"],
                user=self.config["user"],
                password=self.config["password"],
            )
            connection.close()
            return True
        except Exception:
            return False
