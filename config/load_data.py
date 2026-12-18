import numpy as np
import pandas as pd
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent

data_dir = root_dir / "data" / "raw"

def load_csv(file_name):
    file_path = data_dir / file_name
    if not file_path.exists():
        raise FileNotFoundError(f"File {file_name} not found in {data_dir}")
    return pd.read_csv(file_path, low_memory=False)