import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from pathlib import Path
import time

project_root = Path(__file__).resolve().parent.parent

#Config
username = "postgres"
password = "Leksikon88!!"
host = "localhost"
port = 5432
database_name = "formula1"

csv_path = project_root / "data" / "raw" / "formula1DataEngineeringDataset.csv"
table_name = "formula1_raw"

def get_database_engine():

    database_url = URL.create(drivername="postgresql+psycopg2", username=username, password=password, host=host, port=port, database=database_name)
    return create_engine(database_url)

def create_bronze_table(engine):
    create_table_query = f"""
    create table if not exists bronze.{table_name}(
        resultId TEXT,
        raceId TEXT,
        driverId TEXT,
        constructorId TEXT,
        number TEXT,
        grid TEXT,
        position TEXT,
        positionText TEXT,
        positionOrder TEXT,
        points TEXT,
        laps TEXT,
        time TEXT,
        milliseconds TEXT,
        fastestLap TEXT,
        rank TEXT,
        fastestLapTime TEXT,
        fastestLapSpeed TEXT,
        statusId TEXT,
        year TEXT,
        round TEXT,
        circuitId TEXT,
        name_x TEXT,
        date TEXT,
        time_races TEXT,
        url_x TEXT,
        fp1_date TEXT,
        fp1_time TEXT,
        fp2_date TEXT,
        fp2_time TEXT,
        fp3_date TEXT,
        fp3_time TEXT,
        quali_date TEXT,
        quali_time TEXT,
        sprint_date TEXT,
        sprint_time TEXT,
        circuitRef TEXT,
        name_y TEXT,
        location TEXT,
        country TEXT,
        lat TEXT,
        lng TEXT,
        alt TEXT,
        url_y TEXT,
        driverRef TEXT,
        number_drivers TEXT,
        code TEXT,
        forename TEXT,
        surname TEXT,
        dob TEXT,
        nationality TEXT,
        url TEXT,
        constructorRef TEXT,
        name TEXT,
        nationality_constructors TEXT,
        url_constructors TEXT,
        lap TEXT,
        position_laptimes TEXT,
        time_laptimes TEXT,
        milliseconds_laptimes TEXT,
        stop TEXT,
        lap_pitstops TEXT,
        time_pitstops TEXT,
        duration TEXT,
        milliseconds_pitstops TEXT,
        driverStandingsId TEXT,
        points_driverstandings TEXT,
        position_driverstandings TEXT,
        positionText_driverstandings TEXT,
        wins TEXT,
        constructorStandingsId TEXT,
        points_constructorstandings TEXT,
        position_constructorstandings TEXT,
        positionText_constructorstandings TEXT,
        wins_constructorstandings TEXT,
        status TEXT
    );
    """

    with engine.begin() as connection:
        connection.execute(text(create_table_query))

    print("Bronze table created")

def truncate_bronze_table(engine):
    truncate_table_query = f"""
        truncate table bronze.{table_name};
    """

    with engine.begin() as connection:
        connection.execute(text(truncate_table_query))

def full_load(engine, csv_path):
    start_time = time.time()

    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    df = df.drop(columns=["Unnamed: 0"])
    df.columns = df.columns.str.lower()

    csv_len = len(df)

    df.to_sql(name = table_name, con=engine, schema="bronze", if_exists="append", index=False, chunksize=10000)

    end_time = time.time()

    print(f"Successfully loaded {len(df)} rows into bronze.{table_name}.")
    print(f"Loading time: {end_time - start_time:.2f} seconds.")

    return csv_len

def validate_load(engine, csv_len):

    count_query = f"""
        select count(*)
        from bronze.{table_name};
    """

    with engine.connect() as connection:
        db_count = connection.execute(text(count_query)).scalar()

    if csv_len == db_count:
        print(f"Validation successful! CSV: {csv_len}, Database: {db_count}")
    else:
        raise ValueError(f"Validation failed! CSV: {csv_len}, Database: {db_count}")

def main():

    engine = get_database_engine()

    try:
        create_bronze_table(engine)
        truncate_bronze_table(engine)
        csv_len = full_load(engine, csv_path)
        validate_load(engine, csv_len)

        print("Bronze full load completed")

    except Exception as e:
        print(f"Bronze full load failed: {e}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
