from app.services.schema_retriever import (
    retrieve_database_schema,
    format_schema_for_llm
)


def test_schema_retrieval():

    schema = retrieve_database_schema()

    assert "customers" in schema
    assert "products" in schema
    assert "orders" in schema
    assert "order_items" in schema
    assert "payments" in schema


def test_schema_contains_columns():

    schema = retrieve_database_schema()

    assert "customer_id" in [
        column["name"]
        for column in schema["customers"]["columns"]
    ]

    assert "total_amount" in [
        column["name"]
        for column in schema["orders"]["columns"]
    ]


def test_schema_formatting():

    formatted_schema = format_schema_for_llm()

    assert "TABLE: customers" in formatted_schema
    assert "TABLE: orders" in formatted_schema
    assert "FOREIGN KEY:" in formatted_schema