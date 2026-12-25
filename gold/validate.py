from sqlalchemy import text
from project_config import (
    GOLD_SCHEMA,
    SILVER_SCHEMA,
    SILVER_TABLE,
    BRONZE_SCHEMA,
    BRONZE_TABLE,
)
from db_config import get_database_engine
import pandas as pd

# Validate row counts
# Validate duplicated rows
# Validate primary keys and if there are any null keys
# Are there any not so logical values (such as negative age)


# Row count validation
def validate_row_counts(engine):

    query = text(f"""
        with row_counts as (

            select
                'dimdate' as table_name,
                (select count(distinct race_date::date)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where race_date is not null) as expected_rows,
                (select count(*) from {GOLD_SCHEMA}.dimdate) as actual_rows

            union all

            select
                'dimstatus',
                (select count(distinct statusid)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where statusid is not null),
                (select count(*) from {GOLD_SCHEMA}.dimstatus)

            union all

            select
                'dimconstructor',
                (select count(distinct constructorid)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where constructorid is not null),
                (select count(*) from {GOLD_SCHEMA}.dimconstructor)

            union all

            select
                'dimdriver',
                (select count(distinct driverid)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where driverid is not null),
                (select count(*) from {GOLD_SCHEMA}.dimdriver)

            union all

            select
                'dimcircuit',
                (select count(distinct circuitid)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where circuitid is not null),
                (select count(*) from {GOLD_SCHEMA}.dimcircuit)

            union all

            select
                'dimrace',
                (select count(distinct raceid)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where raceid is not null),
                (select count(*) from {GOLD_SCHEMA}.dimrace)

            union all

            select
                'factresult',
                (select count(distinct resultid)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where resultid is not null),
                (select count(*) from {GOLD_SCHEMA}.factresult)

            union all

            select
                'factlap',
                (select count(distinct (raceid, driverid, lap))
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where raceid is not null
                    and driverid is not null
                    and lap is not null),
                (select count(*) from {GOLD_SCHEMA}.factlap)

            union all

            select
                'factpitstop',
                (select count(distinct (raceid, driverid, stop))
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where raceid is not null
                    and driverid is not null
                    and stop is not null),
                (select count(*) from {GOLD_SCHEMA}.factpitstop)

            union all

            select
                'factconstructorstandings',
                (select count(distinct constructorstandingsid)
                 from {SILVER_SCHEMA}.{SILVER_TABLE}
                 where constructorstandingsid is not null
                    and constructorid is not null
                    and raceid is not null),
                (select count(*) from {GOLD_SCHEMA}.factconstructorstandings)
        )

        select
            table_name,
            expected_rows,
            actual_rows,
            case
                when expected_rows = actual_rows then 'PASS'
                else 'FAIL'
            end as validation_status
        from row_counts
        order by table_name;
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["validation_status"] == "FAIL":
            raise ValueError(
                f"Row count validation failed for {row['table_name']}: "
                f"expected {row['expected_rows']}, got {row['actual_rows']}"
            )

    print("Gold row count validation passed!")


# Validate duplicated rows
def validate_duplicated(engine):

    query = text(f"""
        with duplicates as (

            select
                'dimdate' as table_name,
                (select count(*)
                 from (
                     select date_id
                     from {GOLD_SCHEMA}.dimdate
                     group by date_id
                     having count(*) > 1
                 ) d) as duplicate_count

            union all

            select
                'dimstatus',
                (select count(*)
                 from (
                     select statusid
                     from {GOLD_SCHEMA}.dimstatus
                     group by statusid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimconstructor',
                (select count(*)
                 from (
                     select constructorid
                     from {GOLD_SCHEMA}.dimconstructor
                     group by constructorid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimdriver',
                (select count(*)
                 from (
                     select driverid
                     from {GOLD_SCHEMA}.dimdriver
                     group by driverid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimcircuit',
                (select count(*)
                 from (
                     select circuitid
                     from {GOLD_SCHEMA}.dimcircuit
                     group by circuitid
                     having count(*) > 1
                 ) d)

            union all

            select
                'dimrace',
                (select count(*)
                 from (
                     select raceid
                     from {GOLD_SCHEMA}.dimrace
                     group by raceid
                     having count(*) > 1
                 ) d)

            union all

            select
                'factresult',
                (select count(*)
                 from (
                     select resultid
                     from {GOLD_SCHEMA}.factresult
                     group by resultid
                     having count(*) > 1
                 ) d)

            union all

            select
                'factlap',
                (select count(*)
                 from (
                     select raceid, driverid, lap
                     from {GOLD_SCHEMA}.factlap
                     group by raceid, driverid, lap
                     having count(*) > 1
                 ) d)

            union all

            select
                'factpitstop',
                (select count(*)
                 from (
                     select raceid, driverid, stop
                     from {GOLD_SCHEMA}.factpitstop
                     group by raceid, driverid, stop
                     having count(*) > 1
                 ) d)

            union all

            select
                'factconstructorstandings',
                (select count(*)
                 from (
                     select constructorid, raceid
                     from {GOLD_SCHEMA}.factconstructorstandings
                     group by constructorid, raceid
                     having count(*) > 1
                 ) d)
        )

        select *
        from duplicates;
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["duplicate_count"] > 0:
            raise ValueError(
                f"Duplicate records found in {row['table_name']}: "
                f"{row['duplicate_count']}"
            )

    print("Gold duplicate validation passed!")


# Validate primary keys and if there are any null keys
def validate_primary_keys(engine):
    query = text(f"""
        with null_keys as (

            select
                'dimdate' as table_name,
                (select count(*) from {GOLD_SCHEMA}.dimdate
                 where date_id is null) as null_count

            union all

            select
                'dimstatus',
                (select count(*) from {GOLD_SCHEMA}.dimstatus
                 where statusid is null)

            union all

            select
                'dimconstructor',
                (select count(*) from {GOLD_SCHEMA}.dimconstructor
                 where constructorid is null)

            union all

            select
                'dimdriver',
                (select count(*) from {GOLD_SCHEMA}.dimdriver
                 where driverid is null)

            union all

            select
                'dimcircuit',
                (select count(*) from {GOLD_SCHEMA}.dimcircuit
                 where circuitid is null)

            union all

            select
                'dimrace',
                (select count(*) from {GOLD_SCHEMA}.dimrace
                 where raceid is null)

            union all

            select
                'factresult',
                (select count(*) from {GOLD_SCHEMA}.factresult
                 where resultid is null)

            union all

            select
                'factlap',
                (select count(*) from {GOLD_SCHEMA}.factlap
                 where raceid is null
                    or driverid is null
                    or lap is null)

            union all

            select
                'factpitstop',
                (select count(*) from {GOLD_SCHEMA}.factpitstop
                 where raceid is null
                    or driverid is null
                    or stop is null)

            union all

            select
                'factconstructorstandings',
                (select count(*) from {GOLD_SCHEMA}.factconstructorstandings
                 where constructorstandingsid is null)
        )

        select *
        from null_keys;
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["null_count"] > 0:
            raise ValueError(
                f"Null primary keys found in {row['table_name']}: {row['null_count']}"
            )

    print("Gold primary key validation passed!")


# Validate unlogical data


def validate_data(engine):

    query = text(f"""
        with invalid_records as (

            select
                'dimcircuit' as table_name,
                count(*) as invalid_count
            from {GOLD_SCHEMA}.dimcircuit
            where race_location is null
                or trim(race_location) = ''
                or country is null
                or trim(country) = ''

            union all

            select
                'dimrace',
                count(*)
            from {GOLD_SCHEMA}.dimrace
            where race_date is null
                or race_date < date '2012-01-01'
                or race_date > date '2023-12-31'

            union all

            select
                'dimdriver',
                count(*)
            from {GOLD_SCHEMA}.dimdriver
            where forename is null
                or trim(forename) = ''
                or surname is null
                or trim(surname) = ''
                or dob is null

            union all

            select
                'dimconstructor',
                count(*)
            from {GOLD_SCHEMA}.dimconstructor
            where constructor_name is null
                or trim(constructor_name) = ''
                or constructor_nationality is null
                or trim(constructor_nationality) = ''
        )

        select *
        from invalid_records;
    """)

    with engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    for row in results:
        if row["invalid_count"] > 0:
            raise ValueError(
                f"Invalid records found in {row['table_name']}: {row['invalid_count']}"
            )

    print("Gold dimension data validation passed!")


def rows_throughout_layers(engine):
    tables = [
        (BRONZE_SCHEMA, BRONZE_TABLE),
        (SILVER_SCHEMA, SILVER_TABLE),
        (GOLD_SCHEMA, "dimdate"),
        (GOLD_SCHEMA, "dimstatus"),
        (GOLD_SCHEMA, "dimconstructor"),
        (GOLD_SCHEMA, "dimdriver"),
        (GOLD_SCHEMA, "dimcircuit"),
        (GOLD_SCHEMA, "dimrace"),
        (GOLD_SCHEMA, "factresult"),
        (GOLD_SCHEMA, "factlap"),
        (GOLD_SCHEMA, "factpitstop"),
        (GOLD_SCHEMA, "factconstructorstandings"),
    ]

    with engine.connect() as connection:
        for schema, table in tables:
            query = text(f"""
                select count(*)
                from {schema}.{table};
            """)

            row_count = connection.execute(query).scalar()

            print(f"{schema}.{table}: {row_count:,}")


def main():
    engine = get_database_engine()

    try:
        validate_row_counts(engine)
        validate_duplicated(engine)
        validate_primary_keys(engine)
        validate_data(engine)
        rows_throughout_layers(engine)

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
