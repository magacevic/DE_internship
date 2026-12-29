import os
import sys
import importlib
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator
from db_config import get_database_engine
from gold import load

# test_windows_sync
PROJECT_DIR = "/opt/airflow/dags/DE_internship"

os.environ["ENV_FILE"] = ".env.docker"
sys.path.insert(0, PROJECT_DIR)


def run_main(module_name):
    os.chdir(PROJECT_DIR)

    module = importlib.import_module(module_name)
    module.main()


def run_gold_function(function_name):
    os.chdir(PROJECT_DIR)

    engine = get_database_engine()

    try:
        getattr(load, function_name)(engine)
    finally:
        engine.dispose()


def create_main_task(task_id, module_name):
    from airflow.operators.python import PythonOperator

    return PythonOperator(
        task_id=task_id,
        python_callable=run_main,
        op_kwargs={"module_name": module_name},
    )


def create_gold_task(task_id, function_name):
    return PythonOperator(
        task_id=task_id,
        python_callable=run_gold_function,
        op_kwargs={"function_name": function_name},
    )


with DAG(
    dag_id="medallion_full_load",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
) as dag:
    # BRONZE
    bronze_load = create_main_task("bronze_load", "bronze.load")

    bronze_validation = create_main_task("bronze_validation", "bronze.validate")

    # SILVER
    silver_load = create_main_task("silver_load", "silver.load")

    silver_validation = create_main_task("silver_validation", "silver.validate")

    # GOLD - CREATE TABLES
    create_gold_tables = create_gold_task("create_gold_tables", "create_gold_tables")

    # GOLD - DIMENSIONS
    dimensions = [
        create_gold_task(
            f"load_dim{name}",
            f"load_dim{name}",
        )
        for name in [
            "date",
            "status",
            "constructor",
            "driver",
            "circuit",
        ]
    ]

    dimrace = create_gold_task("load_dimrace", "load_dimrace")

    # GOLD - FACT TABLES
    facts = [
        create_gold_task(task_id, function_name)
        for task_id, function_name in [
            ("load_factresult", "load_factresult"),
            ("load_factlap", "load_factlap"),
            ("load_factpitstop", "load_factpitstop"),
            (
                "load_factconstructorstandings",
                "load_factconstructorsstandings",
            ),
        ]
    ]

    # GOLD VALIDATION
    gold_validation = create_main_task("gold_validation", "gold.validate")

    # DEPENDENCIES
    bronze_load >> bronze_validation
    bronze_validation >> silver_load
    silver_load >> silver_validation
    silver_validation >> create_gold_tables

    create_gold_tables >> dimensions
    dimensions >> dimrace

    dimrace >> facts
    facts >> gold_validation
