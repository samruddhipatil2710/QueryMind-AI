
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

FORBIDDEN_FUNCTIONS = {
    "pg_sleep",
    "pg_read_file",
    "pg_read_binary_file",
    "pg_ls_dir",
    "pg_stat_file",
    "pg_terminate_backend",
    "pg_cancel_backend",
    "pg_reload_conf",
    "pg_advisory_lock",
    "pg_try_advisory_lock",
    "lo_import",
    "lo_export",
    "dblink",
    "nextval",
    "setval",
    "set_config",
    "pg_notify",
    "current_setting"
}


def invalid(message: str) -> dict:
    return {
        "is_valid": False,
        "message": message
    }


def validate_sql(sql_query: str) -> dict:
    """
    Validate AI-generated PostgreSQL queries.
    Allows only approved, read-only SELECT queries.
    """

    if not sql_query or not sql_query.strip():
        return invalid("SQL query cannot be empty.")

    try:
        statements = sqlglot.parse(sql_query, read="postgres")

        # Only one SQL statement is allowed
        if len(statements) != 1 or statements[0] is None:
            return invalid("Only one SQL statement is allowed.")

        tree = statements[0]

        # Only SELECT statements are allowed.
        # UNION and other root-level query types are rejected.
        if not isinstance(tree, exp.Select):
            return invalid("Only SELECT queries are allowed.")

        # Check all nodes, including nested queries and CTEs.
        forbidden_nodes = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Merge,
            exp.Drop,
            exp.Create,
            exp.Alter,
            exp.Command,
            exp.Transaction,
        )

        for node_type in forbidden_nodes:
            if tree.find(node_type):
                return invalid(
                    "Query contains a forbidden SQL operation."
                )

        # Reject SELECT INTO
        if tree.args.get("into") is not None:
            return invalid("SELECT INTO is not allowed.")

        # Reject row locking
        if tree.args.get("locks"):
            return invalid("Row locking is not allowed.")

        # Collect CTE names so references to approved CTEs
        # are not mistaken for physical database tables.
        cte_names = {
            cte.alias_or_name.lower()
            for cte in tree.find_all(exp.CTE)
        }

        # Validate every physical table reference,
        # including references in nested queries and CTEs.
        for table in tree.find_all(exp.Table):

            table_name = table.name.lower()

            if table_name in cte_names:
                continue

            if table_name not in ALLOWED_TABLES:
                return invalid(
                    f"Table '{table_name}' is not allowed."
                )

            # Disallow schema-qualified and catalog-qualified tables.
            if table.db or table.catalog:
                return invalid(
                    "Schema-qualified table references are not allowed."
                )

        # Reject dangerous PostgreSQL functions.
        for function in tree.find_all(exp.Func):

            if isinstance(function, exp.Anonymous):
                function_name = function.name.lower()
            else:
                function_name = function.sql_name().lower()

            if function_name in FORBIDDEN_FUNCTIONS:
                return invalid(
                    f"Function '{function_name}' is not allowed."
                )

        # Enforce the maximum output row limit.
        limit = tree.args.get("limit")

        if limit is None:
            tree = tree.limit(MAX_LIMIT)

        else:
            limit_expression = limit.expression

            # Accept only a numeric, non-negative LIMIT.
            if (
                not isinstance(limit_expression, exp.Literal)
                or not limit_expression.is_number
            ):
                tree.set(
                    "limit",
                    exp.Limit(
                        expression=exp.Literal.number(MAX_LIMIT)
                    )
                )

            else:
                requested_limit = int(limit_expression.this)

                if requested_limit < 0:
                    return invalid("Negative LIMIT is not allowed.")

                if requested_limit > MAX_LIMIT:
                    tree.set(
                        "limit",
                        exp.Limit(
                            expression=exp.Literal.number(MAX_LIMIT)
                        )
                    )

        return {
            "is_valid": True,
            "message": "SQL query passed validation.",
            "validated_sql": tree.sql(dialect="postgres")
        }

    except sqlglot.errors.ParseError:
        return invalid("Invalid SQL syntax.")

    except Exception:
        return invalid("SQL validation failed.")
