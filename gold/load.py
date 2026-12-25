from pathlib import Path

from sqlalchemy import text

from db_config import get_database_engine
from project_config import GOLD_SCHEMA
from gold.validate import (
    validate_duplicated,
    validate_row_counts,
    validate_primary_keys,
    validate_data,
    rows_throughout_layers,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DDL_PATH = PROJECT_ROOT / "gold" / "sql" / "ddl.sql"
SQL_PATH = PROJECT_ROOT / "gold" / "sql"


def create_gold_tables(engine):
    with open(DDL_PATH, "r", encoding="utf-8") as file:
        ddl = file.read()

    with engine.begin() as connection:
        connection.execute(text(ddl))

    print("Gold tables created")


def execute_sql(engine, sql_file):

    sql_path = SQL_PATH / sql_file

    try:
        with open(sql_path, "r", encoding="utf-8") as file:
            query = text(file.read())

        with engine.begin() as connection:
            connection.execute(query)

        print(f"Successfully executed: {sql_file}")

    except Exception:
        print(f"Failed to execute: {sql_file}")
        raise


def load_dimensions(engine):

    execute_sql(engine, "dimdate.sql")
    execute_sql(engine, "dimstatus.sql")
    execute_sql(engine, "dimconstructor.sql")
    execute_sql(engine, "dimdriver.sql")
    execute_sql(engine, "dimcircuit.sql")
    execute_sql(engine, "dimrace.sql")

    print("Dimensions successfully loaded.")


def load_facts(engine):

    execute_sql(engine, "factresult.sql")
    execute_sql(engine, "factlap.sql")
    execute_sql(engine, "factpitstop.sql")
    execute_sql(engine, "factconstructorsstandings.sql")

    print("Fact tables successfully loaded.")


def load_gold(engine):

    query_truncate = text(f"""
            TRUNCATE TABLE
                {GOLD_SCHEMA}.factresult,
                {GOLD_SCHEMA}.factlap,
                {GOLD_SCHEMA}.factpitstop,
                {GOLD_SCHEMA}.factconstructorstandings,
                {GOLD_SCHEMA}.dimrace,
                {GOLD_SCHEMA}.dimdate,
                {GOLD_SCHEMA}.dimstatus,
                {GOLD_SCHEMA}.dimconstructor,
                {GOLD_SCHEMA}.dimdriver,
                {GOLD_SCHEMA}.dimcircuit;
        """)

    with engine.begin() as connection:
        connection.execute(query_truncate)

    load_dimensions(engine)

    load_facts(engine)

    print("Gold full load completed!")


def main():

    engine = get_database_engine()

    try:
        create_gold_tables(engine)
        load_gold(engine)

        validate_row_counts(engine)
        validate_duplicated(engine)
        validate_primary_keys(engine)
        validate_data(engine)
        rows_throughout_layers(engine)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
