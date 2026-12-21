from sqlalchemy import text

from db_config import get_database_engine

dim_tables = [
    "dimdate",
    "dimstatus",
    "dimconstructor",
    "dimdriver",
    "dimcircuit",
    "dimrace",
]

fact_tables = [
    "factresult",
    "factlap",
    "factpitstop",
    "factconstructorstandings",
]

all_tables = dim_tables + fact_tables


def validate_row_counts(engine):
    pass


def validate_primary_keys(engine):
    pass


def validate_foreign_keys(engine):
    pass


def validate_null_values(engine):
    pass


def validate_duplicates(engine):
    pass


def validate_data_types(engine):
    pass


def main():

    engine = get_database_engine()

    try:
        print("\n========== GOLD VALIDATION ==========\n")

        validate_row_counts(engine)
        validate_primary_keys(engine)
        validate_foreign_keys(engine)
        validate_null_values(engine)
        validate_duplicates(engine)
        validate_data_types(engine)

        print("\n========== VALIDATION COMPLETED ==========\n")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
