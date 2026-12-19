
import logging
import time
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from app.database.connection import readonly_engine
from app.services.sql_validator import validate_sql


logger = logging.getLogger(__name__)

MAX_ROWS = 1000


def serialize_value(value):
    """Convert database values into JSON-friendly values."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, UUID):
        return str(value)

    return value


def execute_sql(sql_query: str) -> dict:
    """
    Validate and safely execute a SQL query using the read-only database.
    """

    start_time = time.perf_counter()

    # 1. Validate SQL before execution
    validation = validate_sql(sql_query)

    if not validation["is_valid"]:
        return {
            "success": False,
            "validated_sql": None,
            "message": validation["message"],
            "columns": [],
            "rows": [],
            "row_count": 0,
            "execution_time_ms": round(
                (time.perf_counter() - start_time) * 1000, 2
            ),
        }

    validated_sql = validation["validated_sql"]

    try:
        # 2. Execute only through the read-only connection
        with readonly_engine.connect() as connection:
            result = connection.exec_driver_sql(validated_sql)

            # 3. Retrieve at most MAX_ROWS + 1 to detect truncation
            columns = list(result.keys())
            fetched_rows = result.mappings().fetchmany(MAX_ROWS + 1)

            truncated = len(fetched_rows) > MAX_ROWS
            fetched_rows = fetched_rows[:MAX_ROWS]

            # 4. Convert database rows into dictionaries
            rows = [
                {
                    key: serialize_value(value)
                    for key, value in row.items()
                }
                for row in fetched_rows
            ]

        execution_time = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        return {
            "success": True,
            "validated_sql": validated_sql,
            "message": "SQL query executed successfully.",
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "truncated": truncated,
            "execution_time_ms": execution_time,
        }

    except Exception:
        logger.exception("SQL execution failed.")

        execution_time = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        return {
            "success": False,
            "message": "SQL execution failed. Please check the query and database.",
            "columns": [],
            "rows": [],
            "row_count": 0,
            "execution_time_ms": execution_time,
        }
