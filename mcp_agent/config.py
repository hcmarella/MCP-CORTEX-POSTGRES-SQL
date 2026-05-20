import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_SOURCE_TABLES = {
    "postgres": ["users", "orders", "products", "payments", "employees"],
    "snowflake": ["customers", "sales", "events", "sessions", "analytics"],
}

class Config:
    def __init__(self):
        self.postgres = {
            "host": os.getenv("PG_HOST", "localhost"),
            "port": int(os.getenv("PG_PORT", "5432")),
            "database": os.getenv("PG_DATABASE", "postgres"),
            "user": os.getenv("PG_USER", "postgres"),
            "password": os.getenv("PG_PASSWORD", ""),
        }
        self.snowflake = {
            "user": os.getenv("SNOWFLAKE_USER", ""),
            "password": os.getenv("SNOWFLAKE_PASSWORD", ""),
            "account": os.getenv("SNOWFLAKE_ACCOUNT", ""),
            "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE", ""),
            "database": os.getenv("SNOWFLAKE_DATABASE", ""),
            "schema": os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC"),
            "role": os.getenv("SNOWFLAKE_ROLE", ""),
        }
        self.source_tables = self._load_source_tables()

    def _load_source_tables(self):
        postgres_tables = os.getenv("PG_TABLES")
        snowflake_tables = os.getenv("SNOWFLAKE_TABLES")

        return {
            "postgres": [t.strip() for t in postgres_tables.split(",") if t.strip()] if postgres_tables else DEFAULT_SOURCE_TABLES["postgres"],
            "snowflake": [t.strip() for t in snowflake_tables.split(",") if t.strip()] if snowflake_tables else DEFAULT_SOURCE_TABLES["snowflake"],
        }

    def get_source_config(self, source_name: str):
        return getattr(self, source_name)

config = Config()
