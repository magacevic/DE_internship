import pandas as pd
from sqlalchemy import text

from project_config import SILVER_SCHEMA, SILVER_TABLE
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
        values = pd.to_datetime(df[column], format="%H:%M:%S", errors="coerce")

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


def validate_row_count(engine, df):

    query = text(f"""
        SELECT COUNT(*)
        FROM "{SILVER_SCHEMA}"."{SILVER_TABLE}";
    """)

    with engine.connect() as connection:
        db_count = connection.execute(query).scalar()

    expected_count = len(df)

    print(f"Expected rows: {expected_count}")
    print(f"Actual rows: {db_count}")

    if expected_count != db_count:
        raise ValueError(
            f"Row count validation failed! "
            f"Expected: {expected_count}, Actual: {db_count}"
        )

    print("Row count okay")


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
            query, {"schema": SILVER_SCHEMA, "table": SILVER_TABLE}
        ).fetchall()

    for column in columns:
        print(f"{column.column_name}: {column.data_type}")


def validate_after_load(engine, df):

    validate_row_count(engine, df)
    validate_column_types(engine)
    print("\nPost-load validation completed!")


def validate_not_null_counts(df_before, df_after):

    for column in df_before.columns:
        before_count = df_before[column].notna().sum()
        after_count = df_after[column].notna().sum()

        print(f"{column}: before={before_count}, after={after_count}")

        if before_count != after_count:
            raise ValueError(
                f"NOT NULL failed for: {column}. "
                f"Before: {before_count}, After: {after_count}"
            )

        print("Not null values are okay")
