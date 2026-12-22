from sqlalchemy import text
from project_config import GOLD_SCHEMA, GOLD_TABLE
from db_config import get_database_engine
import pandas as pd
from gold.tables import dim_tables, fact_tables


all_tables = dim_tables + fact_tables


def validate_row_counts(engine):

    total_rows = 0

    with engine.connect() as connection:
        for table in all_tables:
            query = text(f"""
                SELECT *
                FROM {GOLD_SCHEMA}.{table}
            """)

            count = connection.execute(query).scalar()

            total_rows += count

            print(f"{table}: {count} rows")

    print(f"Total loaded rows: {total_rows}")


def validate_primary_keys(engine):
    pass


def validate_foreign_keys(engine):
    pass


def validate_not_null_values(engine):

    total_not_null = 0

    query = text("""
                    select column_name
                    from information_schema.columns
                    where table_schema = :schema and table_name = :table
                    order by ordinal_position
                """)

    with engine.connect() as connection:
        for table in all_tables:
            columns = (
                connection.execute(query, {"schema": GOLD_SCHEMA, "table": table})
                .scalars()
                .all()
            )
            print(f"Table: {table}")

            for column in columns:
                query2 = text(f"""
                    select count({column})
                    from {GOLD_SCHEMA}.{table}
                """)

                not_null_count = connection.execute(query2).scalar()

                total_not_null += not_null_count

                print(f"{column}: {not_null_count} NOT NULL values")

    print("\n--------------------------------")
    print(f"TOTAL NOT NULL VALUES IN GOLD: {total_not_null}")


def validate_duplicates(engine):

    total_duplicates = 0

    with engine.connect() as connection:
        for table in all_tables:
            df = pd.read_sql(f'select * from "{GOLD_SCHEMA}"."{table}"', connection)

            duplicates = df.duplicated().sum()

            total_duplicates += duplicates
            print(f"{table}: {duplicates} duplicate rows")

    print(f"Total amount of duplicates: {total_duplicates}")


def validate_data_types(engine):

    total_columns = 0

    query = text("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = :schema
          AND table_name = :table
        ORDER BY ordinal_position;
    """)

    with engine.connect() as connection:
        for table in all_tables:
            columns = connection.execute(
                query, {"schema": GOLD_SCHEMA, "table": table}
            ).fetchall()

            print(f"\nTable: {table}")

            for column in columns:
                print(f"{column.column_name}: {column.data_type}")

                total_columns += 1

    print("\n--------------------------------")
    print(f"Total columns in gold schema: {total_columns}")


def main():

    engine = get_database_engine()

    try:
        print("\n========== GOLD VALIDATION ==========\n")

        validate_row_counts(engine)
        validate_primary_keys(engine)
        validate_foreign_keys(engine)
        validate_not_null_values(engine)
        validate_duplicates(engine)
        validate_data_types(engine)

        print("\n========== VALIDATION COMPLETED ==========\n")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
