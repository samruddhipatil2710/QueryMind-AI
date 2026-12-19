
import sqlglot
from sqlglot import exp


ALLOWED_TABLES = {
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
}

MAX_LIMIT = 1000


def validate_sql(sql_query: str) -> dict:
    """
    Validate AI-generated SQL before execution.
    Only safe, read-only SELECT queries are allowed.
    """

    if not sql_query or not sql_query.strip():
        return {
            "is_valid": False,
            "message": "SQL query cannot be empty."
        }

    try:
        statements = sqlglot.parse(sql_query, read="postgres")

        # Reject empty or multiple statements
        if len(statements) != 1 or statements[0] is None:
            return {
                "is_valid": False,
                "message": "Only one SQL statement is allowed."
            }

        tree = statements[0]

        # Only SELECT queries are allowed
        if not isinstance(tree, exp.Select):
            return {
                "is_valid": False,
                "message": "Only SELECT queries are allowed."
            }

        # Reject dangerous operations
        forbidden_nodes = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Drop,
            exp.Create,
            exp.Alter,
            exp.Command,
        )

        if any(tree.find(node) for node in forbidden_nodes):
            return {
                "is_valid": False,
                "message": "Query contains a forbidden SQL operation."
            }

        # Reject SELECT INTO and row locking
        if tree.args.get("into") is not None:
            return {
                "is_valid": False,
                "message": "SELECT INTO is not allowed."
            }

        if tree.args.get("locks"):
            return {
                "is_valid": False,
                "message": "Row locking is not allowed."
            }

        # Validate table names
        for table in tree.find_all(exp.Table):
            table_name = table.name.lower()

            if table_name not in ALLOWED_TABLES:
                return {
                    "is_valid": False,
                    "message": f"Table '{table_name}' is not allowed."
                }

            if table.db or table.catalog:
                return {
                    "is_valid": False,
                    "message": "Schema-qualified table references are not allowed."
                }

        # Add a LIMIT if the query does not contain one
        if tree.args.get("limit") is None:
            tree = tree.limit(MAX_LIMIT)

        return {
            "is_valid": True,
            "message": "SQL query passed validation.",
            "validated_sql": tree.sql(dialect="postgres")
        }

    except sqlglot.errors.ParseError:
        return {
            "is_valid": False,
            "message": "Invalid SQL syntax."
        }
    except Exception:
        return {
            "is_valid": False,
            "message": "SQL validation failed."
        }
