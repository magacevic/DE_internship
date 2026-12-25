from sqlalchemy import text
from project_config import (
    GOLD_SCHEMA,
    SILVER_SCHEMA,
    SILVER_TABLE,
    BRONZE_SCHEMA,
    BRONZE_TABLE,
)
from db_config import get_database_engine
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_ROOT / "gold" / "sql"

# Validate row counts
# Validate duplicated rows
# Validate primary keys and if there are any null keys
# Are there any not so logical values (such as negative age)


# Row count validation
def validate_row_counts(engine):

    sql_path = SQL_DIR / "validate_row_count.sql"

    with open(sql_path, "r", encoding="utf-8") as file:
        query = text(
            file.read().format(
                GOLD_SCHEMA=GOLD_SCHEMA,
                SILVER_SCHEMA=SILVER_SCHEMA,
                SILVER_TABLE=SILVER_TABLE,
            )
        )

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["validation_status"] == "FAIL":
            raise ValueError(
                f"Row count validation failed for {row['table_name']}: "
                f"expected {row['expected_rows']}, got {row['actual_rows']}"
            )

    print("Gold row count validation passed!")


# Validate duplicated rows
def validate_duplicated(engine):

    sql_path = SQL_DIR / "validate_duplicates.sql"

    with open(sql_path, "r", encoding="utf-8") as file:
        query = text(file.read().format(GOLD_SCHEMA=GOLD_SCHEMA))

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["duplicate_count"] > 0:
            raise ValueError(
                f"Duplicate records found in {row['table_name']}: "
                f"{row['duplicate_count']}"
            )

    print("Gold duplicate validation passed!")


# Validate primary keys and if there are any null keys
def validate_primary_keys(engine):

    sql_path = SQL_DIR / "validate_pk.sql"

    with open(sql_path, "r", encoding="utf-8") as file:
        query = text(file.read().format(GOLD_SCHEMA=GOLD_SCHEMA))

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["null_count"] > 0:
            raise ValueError(
                f"Null primary keys found in {row['table_name']}: {row['null_count']}"
            )

    print("Gold primary key validation passed!")


# Validate unlogical data


def validate_data(engine):

    sql_path = SQL_DIR / "validate_data.sql"

    with open(sql_path, "r", encoding="utf-8") as file:
        query = text(file.read().format(GOLD_SCHEMA=GOLD_SCHEMA))

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["invalid_count"] > 0:
            raise ValueError(
                f"Invalid records found in {row['table_name']}: {row['invalid_count']}"
            )

    print("Gold dimension data validation passed!")


def rows_throughout_layers(engine):
    tables = [
        (BRONZE_SCHEMA, BRONZE_TABLE),
        (SILVER_SCHEMA, SILVER_TABLE),
        (GOLD_SCHEMA, "dimdate"),
        (GOLD_SCHEMA, "dimstatus"),
        (GOLD_SCHEMA, "dimconstructor"),
        (GOLD_SCHEMA, "dimdriver"),
        (GOLD_SCHEMA, "dimcircuit"),
        (GOLD_SCHEMA, "dimrace"),
        (GOLD_SCHEMA, "factresult"),
        (GOLD_SCHEMA, "factlap"),
        (GOLD_SCHEMA, "factpitstop"),
        (GOLD_SCHEMA, "factconstructorstandings"),
    ]

    with engine.connect() as connection:
        for schema, table in tables:
            query = text(f"""
                select count(*)
                from {schema}.{table};
            """)

            row_count = connection.execute(query).scalar()

            print(f"{schema}.{table}: {row_count:,}")


def main():
    engine = get_database_engine()

    try:
        validate_row_counts(engine)
        validate_duplicated(engine)
        validate_primary_keys(engine)
        validate_data(engine)
        rows_throughout_layers(engine)

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
