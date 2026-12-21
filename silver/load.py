from pathlib import Path
from sqlalchemy import text
from db_config import get_database_engine
import pandas as pd
from project_config import (f1_dataset_path,SILVER_SCHEMA,SILVER_TABLE)
from silver.validate import (validate_after_load, validate_before_conversion, validate_after_conversion, integer_columns, decimal_columns, date_columns, time_columns)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DDL_PATH = PROJECT_ROOT / "silver" / "ddl.sql"


def create_silver_table(engine):    #checked

    with open(DDL_PATH, "r", encoding="utf-8") as file:
        ddl = file.read()

    with engine.begin() as connection:
        connection.execute(text(ddl))

    print("Silver table created!")

def extract_from_bronze(engine):   #checked

    query = """
        SELECT *
        FROM bronze.formula1_raw;
    """

    df = pd.read_sql(query, engine)

    print(f"Extracted {len(df)} rows from Bronze.")

    return df

def replace_missing_values(df):   #checked

    df = df.replace(r'^\s*\\N\s*$', None, regex=True)
    df = df.replace(r'^\s*$', None, regex=True)

    print("Missing values converted to NULL.")
    return df

def clean_text_columns(df):

    text_columns = df.select_dtypes(include=["object", "str"]).columns

    for column in text_columns:
        df[column] = df[column].str.strip()

    df = df.replace(r'^\s*$', None, regex=True)

    print("Text columns cleaned.")

    return df

def convert_data_types(df):

    for column in integer_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")

    for column in decimal_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    for column in date_columns:
        df[column] = pd.to_datetime(df[column], errors="coerce").dt.date

    for column in time_columns:
        df[column] = pd.to_datetime(
            df[column],
            format="%H:%M:%S",
            errors="coerce"
        ).dt.time

    print("Data types converted.")

    return df

def rename_columns(df):  #checked

    column_mapping = {
        "name_x": "grand_prix_name",
        "name_y": "circuit_name",
        "url_x": "gp_url",
        "url_y": "circuit_url",
        "date": "race_date",
        "year": "race_year",
        "round": "race_round",
        "number": "number_in_race",
        "number_drivers": "usual_number",
        "laps": "laps_driven",
        "time": "race_time",
        "code": "driver_code",
        "wins": "wins_up_to_race",
        "location": "race_location",
        "url": "url_driver",
        "name": "constructor_name",
        "nationality_constructors": "constructor_nationality"
    }

    df = df.rename(columns=column_mapping)

    print("Columns renamed.")

    return df

def drop_unnecessary_columns(df):  #checked

    columns_to_drop = [
        "fp1_date", "fp1_time",
        "fp2_date", "fp2_time",
        "fp3_date", "fp3_time",
        "sprint_date", "sprint_time"
    ]

    df = df.drop(columns=columns_to_drop, errors="ignore")

    print("Unnecessary columns dropped.")

    return df

def silver_load(df, engine):

    with engine.begin() as connection:

        connection.execute(text(f"TRUNCATE TABLE {SILVER_SCHEMA}.{SILVER_TABLE};"))

        df.to_sql(name = SILVER_TABLE, con=connection, schema = SILVER_SCHEMA, if_exists = "append",
                  index = False, chunksize= 10000)

    print(f"Successfully loaded {len(df)} rows into Silver.")

def main():

    engine = get_database_engine()

    try:
        create_silver_table(engine)

        df = extract_from_bronze(engine)

        df= drop_unnecessary_columns(df)

        df = replace_missing_values(df)

        df = clean_text_columns(df)

        validate_before_conversion(df)

        df = convert_data_types(df)

        df = rename_columns(df)

        validate_after_conversion(df)

        print("Final columns: ")
        print(df.columns.tolist())

        silver_load(df, engine)

        validate_after_load(engine, df)

    finally:
        engine.dispose()

if __name__ == "__main__":
    main()