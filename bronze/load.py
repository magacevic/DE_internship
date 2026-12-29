import time
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from bronze.validate import validate_load
from db_config import get_database_engine
from project_config import BRONZE_SCHEMA, BRONZE_TABLE, f1_dataset_path

project_root = Path(__file__).resolve().parent.parent


def create_bronze_table(engine):

    sql_path = project_root / "bronze" / "ddl.sql"

    with open(sql_path, "r", encoding="utf-8") as file:
        create_table_query = file.read()

    with engine.begin() as connection:
        connection.execute(text(create_table_query))

    print("Bronze table created")


def full_load(engine):
    start_time = time.time()

    df = pd.read_csv(f1_dataset_path, dtype=str, keep_default_na=False)

    with engine.begin() as connection:
        connection.execute(text(f"TRUNCATE TABLE {BRONZE_SCHEMA}.{BRONZE_TABLE}"))

        df = df.drop(columns=["Unnamed: 0"])
        df.columns = df.columns.str.lower()

        csv_len = len(df)

        df.to_sql(
            name=BRONZE_TABLE,
            con=connection,
            schema=BRONZE_SCHEMA,
            if_exists="append",
            index=False,
            chunksize=10000,
        )

    end_time = time.time()

    print(f"Successfully loaded {len(df)} rows into {BRONZE_SCHEMA}.{BRONZE_TABLE}.")
    print(f"Loading time: {end_time - start_time:.2f} seconds.")

    return csv_len


def main():

    engine = get_database_engine()

    try:
        create_bronze_table(engine)
        csv_len = full_load(engine)
        validate_load(engine, csv_len)

        print("Bronze full load completed")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
