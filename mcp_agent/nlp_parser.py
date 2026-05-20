import re
from typing import Dict, List, Optional

SOURCE_HINTS = {
    "postgres": ["postgres", "postgresql", "pg"],
    "snowflake": ["snowflake", "sf"],
}

COMMON_MISSPELLINGS = {
    "wherehouse": "warehouse",
    "wherehouses": "warehouses",
    "warehose": "warehouse",
}

SELECT_PATTERN = re.compile(r"select\s+(.*?)\s+from", re.IGNORECASE)
WHERE_PATTERN = re.compile(r"where\s+(.*)", re.IGNORECASE)
TABLE_NAME_PATTERN = re.compile(r"from\s+([a-zA-Z0-9_]+)", re.IGNORECASE)
RAW_SQL_PATTERN = re.compile(r"^(create|insert|update|delete|drop|alter|truncate|grant|revoke|use|show|describe|desc)\b", re.IGNORECASE)
SHOW_SYSTEM_PATTERN = re.compile(
    r"(?:show|list|what\s+are|what\s+is|display|describe)\s+(?:the\s+)?(?P<object>warehouses|warehouse|databases|schemas|roles|users|tables|views)",
    re.IGNORECASE,
)
SHOW_COMMAND_PATTERN = re.compile(r"^(show|describe|desc)\b", re.IGNORECASE)
CREATE_TABLE_PATTERN = re.compile(
    r"(?:create|make)\s+table\s+(?P<table>[a-zA-Z][a-zA-Z0-9_]*)\s*(?:in\s+(?P<source>postgres|postgresql|pg|snowflake|sf))?\s*(?:with\s+columns?|columns?)\s*(?P<columns>.+)",
    re.IGNORECASE,
)
COLUMN_OF_TABLE_PATTERN = re.compile(r"(?:what is|show|list|get|fetch|find)?\s*(?P<column>[a-zA-Z0-9_]+)\s+of\s+(?P<table>[a-zA-Z0-9_]+)", re.IGNORECASE)
TABLE_OF_PATTERN = re.compile(r"of\s+([a-zA-Z0-9_]+)", re.IGNORECASE)

SYSTEM_COMMANDS = {
    "warehouse": "SHOW WAREHOUSES",
    "warehouses": "SHOW WAREHOUSES",
    "database": "SHOW DATABASES",
    "databases": "SHOW DATABASES",
    "schema": "SHOW SCHEMAS",
    "schemas": "SHOW SCHEMAS",
    "role": "SHOW ROLES",
    "roles": "SHOW ROLES",
    "user": "SHOW USERS",
    "users": "SHOW USERS",
    "table": "SHOW TABLES",
    "tables": "SHOW TABLES",
    "view": "SHOW VIEWS",
    "views": "SHOW VIEWS",
}


def normalize_text(text: str) -> str:
    cleaned = text.strip().lower()
    for wrong, right in COMMON_MISSPELLINGS.items():
        cleaned = cleaned.replace(wrong, right)
    return cleaned


def normalize_column_type(column_type: str) -> str:
    type_map = {
        "int": "INTEGER",
        "integer": "INTEGER",
        "bigint": "BIGINT",
        "smallint": "SMALLINT",
        "string": "VARCHAR",
        "varchar": "VARCHAR",
        "text": "VARCHAR",
        "char": "CHAR",
        "bool": "BOOLEAN",
        "boolean": "BOOLEAN",
        "timestamp": "TIMESTAMP",
        "datetime": "TIMESTAMP",
        "date": "DATE",
        "float": "FLOAT",
        "double": "DOUBLE PRECISION",
        "numeric": "NUMERIC",
    }
    normalized = column_type.strip().lower()
    return type_map.get(normalized, normalized.upper())


def parse_create_table_sql(text: str) -> Optional[str]:
    match = CREATE_TABLE_PATTERN.search(text)
    if not match:
        return None

    table_name = match.group("table")
    columns_text = match.group("columns")
    column_defs = []
    for part in re.split(r",\s*", columns_text):
        tokens = part.strip().split()
        if len(tokens) >= 2:
            column_name = tokens[0]
            column_type = normalize_column_type(tokens[1])
            column_defs.append(f"{column_name} {column_type}")
        elif len(tokens) == 1:
            column_defs.append(f"{tokens[0]} VARCHAR")

    if not column_defs:
        return None

    return f"CREATE TABLE {table_name} ({', '.join(column_defs)})"


def guess_system_query(text: str) -> Optional[str]:
    match = SHOW_SYSTEM_PATTERN.search(text)
    if match:
        return SYSTEM_COMMANDS.get(match.group("object").lower())

    if SHOW_COMMAND_PATTERN.match(text) and " from " not in text.lower():
        return text.strip().upper()

    if "warehouse" in text or "warehouses" in text:
        return "SHOW WAREHOUSES"
    return None


def guess_source(text: str) -> Optional[str]:
    lower = text.lower()
    for source, hints in SOURCE_HINTS.items():
        for hint in hints:
            if hint in lower:
                return source
    return None


def guess_table(text: str, known_tables: Dict[str, List[str]]) -> Optional[str]:
    lower = text.lower()
    for source_tables in known_tables.values():
        for table in source_tables:
            lower_table = table.lower()
            if f" {lower_table}" in lower or lower.endswith(lower_table) or f"{lower_table}s" in lower:
                return table
    explicit = TABLE_NAME_PATTERN.search(text)
    if explicit:
        return explicit.group(1).lower()

    column_of_table = COLUMN_OF_TABLE_PATTERN.search(text)
    if column_of_table:
        return column_of_table.group("table").lower()

    fallback = TABLE_OF_PATTERN.search(text)
    if fallback:
        return fallback.group(1).lower()

    return None


def guess_columns(text: str) -> List[str]:
    match = SELECT_PATTERN.search(text)
    if match:
        cols = match.group(1)
        if cols.strip() == "*":
            return ["*"]
        return [col.strip() for col in cols.split(",") if col.strip()]

    status_match = COLUMN_OF_TABLE_PATTERN.search(text)
    if status_match:
        return [status_match.group("column").lower()]

    if "count" in text or "how many" in text:
        return ["COUNT(*)"]
    return ["*"]


def guess_filters(text: str) -> Optional[str]:
    match = WHERE_PATTERN.search(text)
    if match:
        return match.group(1).strip()
    return None


def determine_intent(text: str) -> str:
    lower = text.lower()
    if any(keyword in lower for keyword in ["show", "list", "get", "fetch", "find"]):
        return "query"
    if any(keyword in lower for keyword in ["create", "insert", "update", "delete"]):
        return "update"
    return "query"


def parse_natural_language(text: str, known_tables: Dict[str, List[str]]) -> Dict[str, Optional[str]]:
    normalized = normalize_text(text)
    source = guess_source(normalized)
    system_query = guess_system_query(normalized)
    create_table_sql = parse_create_table_sql(normalized)
    raw_sql = create_table_sql or (text.strip() if not system_query and RAW_SQL_PATTERN.match(normalized) else None)
    table = None if system_query or raw_sql else guess_table(normalized, known_tables)
    columns = guess_columns(normalized)
    filters = guess_filters(normalized)
    intent = determine_intent(normalized)

    return {
        "intent": intent,
        "source": source,
        "table": table,
        "columns": columns,
        "filters": filters,
        "system_query": system_query,
        "raw_sql": raw_sql,
        "raw_text": text,
    }


def build_sql(parsed: Dict[str, Optional[str]]) -> str:
    if parsed.get("raw_sql"):
        return parsed["raw_sql"]
    if parsed["intent"] != "query":
        return parsed.get("raw_sql") or parsed.get("system_query") or ""
    if parsed.get("system_query"):
        return parsed["system_query"]
    if not parsed["table"]:
        raise ValueError("Could not determine a table from the NLP query.")
    columns = ", ".join(parsed["columns"]) if parsed["columns"] else "*"
    sql = f"SELECT {columns} FROM {parsed['table']}"
    if parsed["filters"]:
        sql += f" WHERE {parsed['filters']}"
    sql += " LIMIT 100"
    return sql
