import os
import sys
import importlib
from datetime import datetime, timedelta

PROJECT_DIR = "/opt/airflow/dags/DE_internship"

sys.path.insert(0, PROJECT_DIR)

from airflow import DAG
from airflow.operators.python import PythonOperator
from db_config import get_database_engine
from gold import load


def run_main(module_name):
    os.chdir(PROJECT_DIR)

    module = importlib.import_module(module_name)
    module.main()


def run_gold_function(function):
    os.chdir(PROJECT_DIR)

    engine = get_database_engine()

    try:
        function(engine)
    finally:
        engine.dispose()


def create_main_task(task_id, module_name):
    return PythonOperator(
        task_id=task_id,
        python_callable=run_main,
        op_kwargs={"module_name": module_name},
    )


def create_gold_task(task_id, function):
    return PythonOperator(
        task_id=task_id,
        python_callable=run_gold_function,
        op_kwargs={"function": function},
    )


with DAG(
    dag_id="medallion_full_load",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
) as dag:
    # BRONZE
    bronze_load = create_main_task("bronze_load", "bronze.load")

    bronze_validation = create_main_task("bronze_validation", "bronze.validate")

    # SILVER
    silver_load = create_main_task("silver_load", "silver.load")

    silver_validation = create_main_task("silver_validation", "silver.validate")

    # GOLD - CREATE TABLES
    create_gold_tables = create_gold_task(
        "create_gold_tables",
        load.create_gold_tables,
    )

    # GOLD - DIMENSIONS
    dimensions = [
        create_gold_task("load_dimdate", load.load_dimdate),
        create_gold_task("load_dimstatus", load.load_dimstatus),
        create_gold_task("load_dimconstructor", load.load_dimconstructor),
        create_gold_task("load_dimdriver", load.load_dimdriver),
        create_gold_task("load_dimcircuit", load.load_dimcircuit),
    ]

    dimrace = create_gold_task("load_dimrace", load.load_dimrace)

    # GOLD - FACT TABLES
    facts = [
        create_gold_task("load_factresult", load.load_factresult),
        create_gold_task("load_factlap", load.load_factlap),
        create_gold_task("load_factpitstop", load.load_factpitstop),
        create_gold_task(
            "load_factconstructorstandings",
            load.load_factconstructorsstandings,
        ),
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
