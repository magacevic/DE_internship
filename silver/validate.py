from sqlalchemy import text
from project_config import (SILVER_SCHEMA, SILVER_TABLE)
import pandas as pd

integer_columns = [
    "resultid",
    "raceid",
    "driverid",
    "constructorid",
    "number",
    "grid",
    "position",
    "positionorder",
    "laps",
    "milliseconds",
    "fastestlap",
    "rank",
    "statusid",
    "year",
    "round",
    "circuitid",
    "alt",
    "number_drivers",
    "lap",
    "position_laptimes",
    "milliseconds_laptimes",
    "stop",
    "lap_pitstops",
    "milliseconds_pitstops",
    "driverstandingsid",
    "position_driverstandings",
    "wins",
    "constructorstandingsid",
    "position_constructorstandings",
    "wins_constructorstandings"
]

decimal_columns = [
    "points",
    "fastestlapspeed",
    "lat",
    "lng",
    "points_driverstandings",
    "points_constructorstandings"
]

date_columns = [
    "date",
    "dob",
    "quali_date"
]

time_columns = [
    "time_races",
    "quali_time"
]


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

    for column in integer_columns:

        values = pd.to_numeric(df[column], errors="coerce")

        invalid = (
            df[column].notna() &
            (
                values.isna() |
                (values % 1 != 0)
            )
        )

        print(f"{column}: {invalid.sum()} invalid values")

    for column in decimal_columns:

        values = pd.to_numeric(df[column], errors="coerce")

        invalid = df[column].notna() & values.isna()

        print(f"{column}: {invalid.sum()} invalid values")


def validate_date_columns(df):

    print("\nDate columns validation:")

    for column in date_columns:

        values = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        invalid = df[column].notna() & values.isna()

        print(f"{column}: {invalid.sum()} invalid values")

def validate_time_columns(df):

    print("\nTime columns validation:")

    for column in time_columns:

        values = pd.to_datetime(
            df[column],
            format="%H:%M:%S",
            errors="coerce"
        )

        invalid = df[column].notna() & values.isna()

        print(f"{column}: {invalid.sum()} invalid values")


def check_data_types(df):

    print("\nData types after conversion:")

    print(df.dtypes)


def validate_before_conversion(df):

    check_missing_values(df)

    check_duplicates(df)

    validate_numeric_columns(df)

    validate_date_columns(df)

    validate_time_columns(df)


def validate_after_conversion(df):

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

    if expected_count == db_count:
        print("Row count validation passed!")
    else:
        print("Row count validation failed!")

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
                "table": SILVER_TABLE
            }
        ).fetchall()

    for column in columns:
        print(f"{column.column_name}: {column.data_type}")


def validate_after_load(engine, df):

    validate_row_count(engine, df)
    validate_column_types(engine)
    print("\nPost-load validation completed!")