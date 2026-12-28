from pathlib import Path

from sqlalchemy import text

from db_config import get_database_engine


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


# DIMENSIONS


def load_dimdate(engine):
    execute_sql(engine, "dimdate.sql")


def load_dimstatus(engine):
    execute_sql(engine, "dimstatus.sql")


def load_dimconstructor(engine):
    execute_sql(engine, "dimconstructor.sql")


def load_dimdriver(engine):
    execute_sql(engine, "dimdriver.sql")


def load_dimcircuit(engine):
    execute_sql(engine, "dimcircuit.sql")


def load_dimrace(engine):
    execute_sql(engine, "dimrace.sql")


# FACT TABLES


def load_factresult(engine):
    execute_sql(engine, "factresult.sql")


def load_factlap(engine):
    execute_sql(engine, "factlap.sql")


def load_factpitstop(engine):
    execute_sql(engine, "factpitstop.sql")


def load_factconstructorsstandings(engine):
    execute_sql(engine, "factconstructorstandings.sql")


def load_dimensions(engine):
    load_dimdate(engine)
    load_dimstatus(engine)
    load_dimconstructor(engine)
    load_dimdriver(engine)
    load_dimcircuit(engine)
    load_dimrace(engine)

    print("Dimensions successfully loaded.")


def load_facts(engine):
    load_factresult(engine)
    load_factlap(engine)
    load_factpitstop(engine)
    load_factconstructorsstandings(engine)

    print("Fact tables successfully loaded.")


def load_gold(engine):
    create_gold_tables(engine)
    load_dimensions(engine)
    load_facts(engine)

    print("Gold full load completed!")


def main():
    engine = get_database_engine()

    try:
        load_gold(engine)

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
