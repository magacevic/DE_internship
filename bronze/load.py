import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path
import time
from db_config import get_database_engine

from project_config import (f1_dataset_path,BRONZE_SCHEMA,BRONZE_TABLE)

project_root = Path(__file__).resolve().parent.parent

def create_bronze_table(engine):

    sql_path = project_root / "bronze" / "ddl" / "create_bronze_table.sql"

    with open(sql_path, "r", encoding="utf-8") as file:
        create_table_query = file.read()

    with engine.begin() as connection:
        connection.execute(text(create_table_query))

    print("Bronze table created")
    

def full_load(engine, csv_path):
    start_time = time.time()

    with engine.begin() as connection:

        connection.execute(text(f"TRUNCATE TABLE {BRONZE_SCHEMA}.{BRONZE_TABLE}"))

        df = pd.read_csv(f1_dataset_path, dtype=str, keep_default_na=False)
        df = df.drop(columns=["Unnamed: 0"])
        df.columns = df.columns.str.lower()

        csv_len = len(df)

        df.to_sql(name = BRONZE_TABLE, con=engine, schema=BRONZE_SCHEMA, if_exists="append", index=False, chunksize=10000)

        db_count = connection.execute(text(f"SELECT COUNT(*) FROM {BRONZE_SCHEMA}.{BRONZE_TABLE}")).scalar()

        if csv_len != db_count:
            raise ValueError("Fail")

    end_time = time.time()

    print(f"Successfully loaded {len(df)} rows into bronze.{BRONZE_TABLE}.")
    print(f"Loading time: {end_time - start_time:.2f} seconds.")

    return csv_len

def validate_load(engine, csv_len):

    count_query = f"""
        select count(*)
        from {BRONZE_SCHEMA}.{BRONZE_TABLE};
    """

    with engine.connect() as connection:
        db_count = connection.execute(text(count_query)).scalar()

    if csv_len == db_count:
        print(f"Validation successful! CSV: {csv_len}, Database: {db_count}")
    else:
        raise ValueError(f"Validation failed! CSV: {csv_len}, Database: {db_count}")

def main():

    engine = get_database_engine()

    try:
        create_bronze_table(engine)
        csv_len = full_load(engine, f1_dataset_path)
        validate_load(engine, csv_len)

        print("Bronze full load completed")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
