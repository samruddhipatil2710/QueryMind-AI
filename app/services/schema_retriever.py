from sqlalchemy import inspect
from app.database.connection import engine


ALLOWED_TABLES = {
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
}


def retrieve_database_schema():

    inspector = inspect(engine)

    schema = {}

    for table_name in inspector.get_table_names():

        if table_name not in ALLOWED_TABLES:
            continue

        columns = inspector.get_columns(table_name)

        primary_keys = inspector.get_pk_constraint(table_name)

        foreign_keys = inspector.get_foreign_keys(table_name)

        schema[table_name] = {
            "columns": [
                {
                    "name": column["name"],
                    "type": str(column["type"]),
                    "nullable": column["nullable"]
                }
                for column in columns
            ],

            "primary_key": primary_keys.get("constrained_columns", []),

            "foreign_keys": [
                {
                    "columns": fk["constrained_columns"],
                    "references_table": fk["referred_table"],
                    "references_columns": fk["referred_columns"]
                }
                for fk in foreign_keys
            ]
        }

    return schema


def format_schema_for_llm():

    schema = retrieve_database_schema()

    formatted_schema = ""

    for table_name, details in schema.items():

        formatted_schema += f"\nTABLE: {table_name}\n"

        for column in details["columns"]:
            formatted_schema += (
                f"- {column['name']} ({column['type']})\n"
            )

        formatted_schema += (
            f"PRIMARY KEY: {details['primary_key']}\n"
        )

        for fk in details["foreign_keys"]:
            formatted_schema += (
                f"FOREIGN KEY: {fk['columns']} "
                f"REFERENCES {fk['references_table']}"
                f"({fk['references_columns']})\n"
            )

    return formatted_schema