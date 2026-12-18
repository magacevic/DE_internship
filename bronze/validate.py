from sqlalchemy import text
from project_config import BRONZE_SCHEMA, BRONZE_TABLE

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