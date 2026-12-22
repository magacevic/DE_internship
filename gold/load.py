from pathlib import Path

import pandas as pd
from sqlalchemy import text

from db_config import get_database_engine
from project_config import SILVER_SCHEMA, SILVER_TABLE, GOLD_SCHEMA
from gold.tables import dim_tables, fact_tables

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DDL_PATH = PROJECT_ROOT / "gold" / "sql" / "ddl.sql"


def create_gold_tables(engine):
    with open(DDL_PATH, "r", encoding="utf-8") as file:
        ddl = file.read()

    with engine.begin() as connection:
        connection.execute(text(ddl))

    print("Gold tables created")


def transform_data(df):

    # dimdate table
    dimdate = df[["race_date"]].copy()

    dimdate["race_date"] = pd.to_datetime(dimdate["race_date"], errors="coerce")
    dimdate["year"] = dimdate["race_date"].dt.year
    dimdate["month"] = dimdate["race_date"].dt.month
    dimdate["day"] = dimdate["race_date"].dt.day
    dimdate["season"] = dimdate["month"].map(
        {
            12: "Winter",
            1: "Winter",
            2: "Winter",
            3: "Spring",
            4: "Spring",
            5: "Spring",
            6: "Summer",
            7: "Summer",
            8: "Summer",
            9: "Autumn",
            10: "Autumn",
            11: "Autumn",
        }
    )

    dimdate["race_date"] = dimdate["race_date"].dt.date
    dimdate = dimdate.rename(columns={"race_date": "date_id"})
    dimdate = dimdate.drop_duplicates(subset=["date_id"])

    # dimstatus
    dimstatus = df[["statusid", "status"]].copy()

    dimstatus = dimstatus.drop_duplicates(subset=["statusid"])

    # dimconstructor
    dimconstructor = df[
        [
            "constructorid",
            "constructorref",
            "constructor_name",
            "constructor_nationality",
            "url_constructors",
        ]
    ].copy()

    dimconstructor = dimconstructor.drop_duplicates(subset=["constructorid"])

    # dimdriver
    dimdriver = df[
        [
            "driverid",
            "driverref",
            "driver_code",
            "forename",
            "surname",
            "dob",
            "nationality",
            "usual_number",
            "url_driver",
        ]
    ].copy()

    dimdriver["dob"] = pd.to_datetime(dimdriver["dob"], errors="coerce").dt.date

    dimdriver = dimdriver.drop_duplicates(subset=["driverid"])

    # dimcircuit
    dimcircuit = df[
        [
            "circuitid",
            "circuitref",
            "circuit_name",
            "race_location",
            "country",
            "lat",
            "lng",
            "alt",
            "circuit_url",
        ]
    ].copy()

    dimcircuit = dimcircuit.drop_duplicates(subset=["circuitid"])

    # dimrace
    dimrace = df[
        [
            "raceid",
            "circuitid",
            "race_year",
            "race_round",
            "grand_prix_name",
            "race_date",
            "time_races",
            "gp_url",
            "quali_date",
        ]
    ].copy()

    dimrace["race_date"] = pd.to_datetime(dimrace["race_date"], errors="coerce").dt.date

    dimrace["quali_date"] = pd.to_datetime(
        dimrace["quali_date"], errors="coerce"
    ).dt.date

    dimrace = dimrace.drop_duplicates(subset=["raceid"])

    # FACT
    # factresult
    factresult = df[
        [
            "resultid",
            "raceid",
            "driverid",
            "constructorid",
            "circuitid",
            "statusid",
            "race_date",
            "number_in_race",
            "grid",
            "laps_driven",
            "position",
            "positiontext",
            "positionorder",
            "points",
            "milliseconds",
            "fastestlap",
            "rank",
            "fastestlaptime",
            "fastestlapspeed",
            "driverstandingsid",
            "points_driverstandings",
            "position_driverstandings",
            "positiontext_driverstandings",
            "wins_up_to_race",
        ]
    ].copy()

    factresult["race_date"] = pd.to_datetime(
        factresult["race_date"], errors="coerce"
    ).dt.date

    factresult = factresult.rename(
        columns={
            "points_driverstandings": "cumulative_points_driver",
            "position_driverstandings": "cumulative_position_driver",
            "positiontext_driverstandings": "cumulative_positiontext_driver",
        }
    )

    factresult = factresult.drop_duplicates()

    # factlap
    factlap = df[
        [
            "driverid",
            "raceid",
            "lap",
            "position_laptimes",
            "milliseconds_laptimes",
        ]
    ].copy()

    factlap = factlap.drop_duplicates()

    # factpitstop
    factpitstop = df[
        [
            "driverid",
            "raceid",
            "stop",
            "lap_pitstops",
            "time_pitstops",
            "milliseconds_pitstops",
        ]
    ].copy()

    factpitstop = factpitstop.drop_duplicates()

    # factconstructorstandings
    factconstructorstandings = df[
        [
            "constructorstandingsid",
            "constructorid",
            "raceid",
            "points_constructorstandings",
            "position_constructorstandings",
            "positiontext_constructorstandings",
            "wins_constructorstandings",
        ]
    ].copy()

    factconstructorstandings = factconstructorstandings.drop_duplicates()

    # transformed tables
    transformed_tables = {
        "dimdate": dimdate,
        "dimstatus": dimstatus,
        "dimconstructor": dimconstructor,
        "dimdriver": dimdriver,
        "dimcircuit": dimcircuit,
        "dimrace": dimrace,
        "factresult": factresult,
        "factlap": factlap,
        "factpitstop": factpitstop,
        "factconstructorstandings": factconstructorstandings,
    }

    return transformed_tables


def load_dimensions(engine, transformed_tables):

    for table in dim_tables:
        df = transformed_tables[table]

        df.to_sql(
            name=table,
            con=engine,
            schema=GOLD_SCHEMA,
            if_exists="append",
            index=False,
            chunksize=10000,
        )

        print(f"Successfully loaded {len(df)} rows into {table}.")


def load_facts(engine, transformed_tables):
    for table in fact_tables:
        df = transformed_tables[table]

        df.to_sql(
            name=table,
            con=engine,
            schema=GOLD_SCHEMA,
            if_exists="append",
            index=False,
            chunksize=10000,
        )

        print(f"Successfully loaded {len(df)} rows into {table}.")


def load_gold(engine):

    query = text(f"""
        SELECT *
        FROM {SILVER_SCHEMA}.{SILVER_TABLE}
    """)

    df = pd.read_sql(query, con=engine)
    print(f"Extracted {len(df)} rows from Silver.")

    transformed_tables = transform_data(df)
    print("Data transformation completed.")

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

    load_dimensions(engine, transformed_tables)
    print("Dimensions successfully loaded.")

    load_facts(engine, transformed_tables)
    print("Fact tables successfully loaded.")

    # print("Gold full load completed!")


def main():

    engine = get_database_engine()

    try:
        create_gold_tables(engine)
        load_gold(engine)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
