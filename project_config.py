from pathlib import Path

project_root = Path(__file__).resolve().parent

data_path = project_root / "data"
raw_data_path = data_path / "raw"

f1_dataset_path = raw_data_path / "formula1DataEngineeringDataset.csv"

BRONZE_SCHEMA = "bronze"
BRONZE_TABLE = "formula1_raw"
SILVER_SCHEMA = "silver"
SILVER_TABLE = "formula1_clean"
GOLD_SCHEMA = "gold"
GOLD_TABLE = "formula1_gold"
