from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

#Config
username = "postgres"
password = "Leksikon88!!"
host = "localhost"
port = 5432
database_name = "formula1"

def get_admin_engine():

    admin_url = URL.create(drivername="postgresql+psycopg2", username=username, password=password, host=host, port=port, database="postgres")
    return create_engine(admin_url, isolation_level="AUTOCOMMIT")

def create_database(engine):

    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name":database_name})
        if result.fetchone() is None:
            quoted_name = engine.dialect.identifier_preparer.quote(database_name)
            connection.exec_driver_sql(f"CREATE DATABASE {quoted_name}")
            print(f"Database '{database_name}' created")
        else:
            print(f"Database '{database_name}' already exists")

def get_database_engine():

    database_url = URL.create(drivername="postgresql+psycopg2", username=username, password=password, host=host, port=port, database=database_name)
    return create_engine(database_url)

def create_schemas(engine):

    schemas = ["bronze", "silver", "gold"]

    with engine.begin() as connection:
        for schema in schemas:
            connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))
            print(f"Schema '{schema}' is ready.")

def main():

    admin_engine = get_admin_engine()
    try:
        create_database(admin_engine)
    except Exception as e:
        print(f"Error while creating database: {e}")
        return
    finally:
        admin_engine.dispose()

    try:
        engine = get_database_engine()
        create_schemas(engine)
    except Exception as e:
        print(f"Error while setting up database: {e}")
    finally:
        if engine is not None:
            engine.dispose()

if __name__ == "__main__":
    main()
