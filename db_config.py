import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

project_root = Path(__file__).resolve().parent

env_file = os.getenv("ENV_FILE", ".env")
load_dotenv(project_root / env_file)

environment = os.getenv("ENVIRONMENT", "local")

if environment == "docker":
    db_host = os.getenv("DB_HOST_DOCKER")
else:
    db_host = os.getenv("DB_HOST")

# Config
username = os.getenv("DB_USERNAME")
password = os.getenv("DB_PASSWORD")
host = db_host
port = int(os.getenv("DB_PORT"))
database_name = os.getenv("DB_NAME")


def get_admin_engine():

    admin_url = URL.create(
        drivername="postgresql+psycopg2",
        username=username,
        password=password,
        host=host,
        port=port,
        database="postgres",
    )
    return create_engine(admin_url, isolation_level="AUTOCOMMIT")


def create_database(engine):

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": database_name},
        )
        if result.fetchone() is None:
            quoted_name = engine.dialect.identifier_preparer.quote(database_name)
            connection.exec_driver_sql(f"CREATE DATABASE {quoted_name}")
            print(f"Database '{database_name}' created")
        else:
            print(f"Database '{database_name}' already exists")


def get_database_engine():

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=username,
        password=password,
        host=host,
        port=port,
        database=database_name,
    )
    return create_engine(database_url)


def main():

    admin_engine = get_admin_engine()
    try:
        create_database(admin_engine)
    finally:
        admin_engine.dispose()


if __name__ == "__main__":
    main()
