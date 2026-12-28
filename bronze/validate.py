import pandas as pd
from sqlalchemy import text

from db_config import get_database_engine
from project_config import BRONZE_SCHEMA, BRONZE_TABLE, f1_dataset_path


def validate_load(engine):

    csv_len = sum(
        len(chunk)
        for chunk in pd.read_csv(
            f1_dataset_path,
            dtype=str,
            keep_default_na=False,
            chunksize=10000,
        )
    )

    count_query = f"""
        SELECT COUNT(*)
        FROM {BRONZE_SCHEMA}.{BRONZE_TABLE};
    """

    with engine.connect() as connection:
        db_count = connection.execute(text(count_query)).scalar_one()

    if csv_len == db_count:
        print(f"Validation successful! CSV: {csv_len}, Database: {db_count}")
    else:
        raise ValueError(f"Validation failed! CSV: {csv_len}, Database: {db_count}")


def main():

    engine = get_database_engine()

    try:
        validate_load(engine)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
