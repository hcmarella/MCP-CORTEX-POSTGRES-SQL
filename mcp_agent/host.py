import argparse

from mcp_agent.client import create_client


def main() -> None:
    parser = argparse.ArgumentParser(description="MCP NLP query router host")
    parser.add_argument(
        "--query",
        "-q",
        help="Natural language query to execute against Postgres or Snowflake.",
    )
    parser.add_argument(
        "--check-snowflake",
        action="store_true",
        help="Check whether Snowflake connectivity works.",
    )
    parser.add_argument(
        "--check-postgres",
        action="store_true",
        help="Check whether Postgres connectivity works.",
    )
    args = parser.parse_args()

    client = create_client()
    if args.check_snowflake:
        status = client.router.snowflake.test_connection()
        print("Snowflake connected:" if status else "Snowflake connection failed")
        return
    if args.check_postgres:
        status = client.router.postgres.test_connection()
        print("Postgres connected:" if status else "Postgres connection failed")
        return
    if args.query:
        result = client.query(args.query)
        print("Source:", result["source"])
        print("SQL:", result["sql"])
        if result["rows"]:
            print("Rows:")
            for row in result["rows"]:
                print(row)
        else:
            print("Statement executed successfully.")
        return

    print("MCP NLP Query Router")
    print("Type a question like: 'Get customers from snowflake' or 'Show users from postgres'\n")
    while True:
        try:
            text = input("Query> ").strip()
            if not text:
                continue
            if text.lower() in {"exit", "quit", "q"}:
                break
            result = client.query(text)
            print("Source:", result["source"])
            print("SQL:", result["sql"])
            if result["rows"]:
                for row in result["rows"]:
                    print(row)
            else:
                print("Statement executed successfully.")
            print()
        except KeyboardInterrupt:
            break
        except Exception as exc:
            print("Error:", exc)
            print()
