import pandas as pd
from sqlalchemy import text

from db_config import get_database_engine
from project_config import (
    SILVER_SCHEMA,
    SILVER_TABLE,
    BRONZE_SCHEMA,
    BRONZE_TABLE,
)
from silver.columns_config import (
    integer_columns,
    decimal_columns,
    date_columns,
    time_columns,
)


def raise_if_invalid(invalid_counts, validation_name):
    errors = {column: count for column, count in invalid_counts.items() if count > 0}

    if errors:
        raise ValueError(f"{validation_name} failed! Invalid values: {errors}")


def check_missing_values(df):
    missing = df.isna().sum()
    missing = missing[missing > 0].sort_values(ascending=False)

    print("\nMissing values per column:")

    if missing.empty:
        print("No missing values found.")
    else:
        print(missing)

    print(f"\nTotal missing values: {df.isna().sum().sum()}")
    print(f"Columns with missing values: {len(missing)}")


def check_duplicates(df):
    duplicates = df.duplicated().sum()
    print(f"\nTotal duplicate rows: {duplicates}")


def validate_numeric_columns(df):
    print("\nNumeric columns validation:")
    invalid_counts = {}

    for column in integer_columns:
        values = pd.to_numeric(df[column], errors="coerce")
        invalid = df[column].notna() & (values.isna() | (values % 1 != 0))

        invalid_counts[column] = int(invalid.sum())
        print(f"{column}: {invalid.sum()} invalid values")

    for column in decimal_columns:
        values = pd.to_numeric(df[column], errors="coerce")
        invalid = df[column].notna() & values.isna()

        invalid_counts[column] = int(invalid.sum())
        print(f"{column}: {invalid.sum()} invalid values")

    raise_if_invalid(invalid_counts, "Numeric columns validation")


def validate_date_columns(df):
    print("\nDate columns validation:")
    invalid_counts = {}

    for column in date_columns:
        values = pd.to_datetime(df[column], errors="coerce")
        invalid = df[column].notna() & values.isna()

        invalid_counts[column] = int(invalid.sum())
        print(f"{column}: {invalid.sum()} invalid values")

    raise_if_invalid(invalid_counts, "Date columns validation")


def validate_time_columns(df):
    print("\nTime columns validation:")
    invalid_counts = {}

    for column in time_columns:
        values = pd.to_datetime(
            df[column],
            format="%H:%M:%S",
            errors="coerce",
        )
        invalid = df[column].notna() & values.isna()

        invalid_counts[column] = int(invalid.sum())
        print(f"{column}: {invalid.sum()} invalid values")

    raise_if_invalid(invalid_counts, "Time columns validation")


def check_data_types(df):
    print("\nData types after conversion:")
    print(df.dtypes)


def validate_before_conversion(df):
    check_missing_values(df)
    check_duplicates(df)
    validate_numeric_columns(df)
    validate_date_columns(df)
    validate_time_columns(df)


def validate(df):
    check_data_types(df)
    print("\nValidation completed!")


def validate_row_count(engine):
    query = text(f"""
        SELECT
            (SELECT COUNT(*)
             FROM "{BRONZE_SCHEMA}"."{BRONZE_TABLE}") AS bronze_count,

            (SELECT COUNT(*)
             FROM "{SILVER_SCHEMA}"."{SILVER_TABLE}") AS silver_count;
    """)

    with engine.connect() as connection:
        result = connection.execute(query).one()

    bronze_count = result.bronze_count
    silver_count = result.silver_count

    print(f"\nBronze rows: {bronze_count}")
    print(f"Silver rows: {silver_count}")

    if bronze_count != silver_count:
        raise ValueError(
            "Row count validation failed! "
            f"Bronze: {bronze_count}, Silver: {silver_count}"
        )

    print("Row count validation passed!")


def validate_column_types(engine):
    query = text("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = :schema
          AND table_name = :table
        ORDER BY ordinal_position;
    """)

    with engine.connect() as connection:
        columns = connection.execute(
            query,
            {
                "schema": SILVER_SCHEMA,
                "table": SILVER_TABLE,
            },
        ).fetchall()

    if not columns:
        raise ValueError(
            f"Silver table {SILVER_SCHEMA}.{SILVER_TABLE} "
            "does not exist or has no columns."
        )

    print("\nSilver column types:")

    for column in columns:
        print(f"{column.column_name}: {column.data_type}")

    print("Column types retrieved successfully!")


def validate_after_load(engine):
    validate_row_count(engine)
    validate_column_types(engine)

    print("\nSilver post-load validation completed!")


def validate_not_null_counts(df_before, df_after):
    mismatch = {}

    for column in df_before.columns:
        before_count = df_before[column].notna().sum()
        after_count = df_after[column].notna().sum()

        if before_count != after_count:
            mismatch[column] = {
                "before": before_count,
                "after": after_count,
            }

    if mismatch:
        raise ValueError(f"NOT NULL mismatches. Differences: {mismatch}")

    print(f"NOT NULL validation passed for all {len(df_before.columns)} columns.")


def main():
    engine = get_database_engine()

    try:
        validate_after_load(engine)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
