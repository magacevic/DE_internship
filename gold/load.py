from pathlib import Path

import pandas as pd
from sqlalchemy import text

from db_config import get_database_engine
from project_config import SILVER_SCHEMA, SILVER_TABLE

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DDL_PATH = PROJECT_ROOT / "gold" / "ddl.sql"


def create_gold_tables(engine):
    with open(DDL_PATH, "r", encoding="utf-8") as file:
        ddl = file.read()

    with engine.begin() as connection:
        connection.execute(text(ddl))

    print("Gold tables created")


def extract_from_silver(engine):
    query = f"""
        SELECT *
        FROM {SILVER_SCHEMA}.{SILVER_TABLE};
    """

    df = pd.read_sql(query, engine)

    print(f"Extracted {len(df)} rows from Silver.")

    return df


def transform_data(df):

    # We have fact and dim tables, it is important that pkeys dont have nulls and are unique
    pass


def load_dimensions():
    pass


def load_facts():
    pass


def load_gold():
    pass


def main():

    engine = get_database_engine()

    try:
        create_gold_tables(engine)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
