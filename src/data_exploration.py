import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from load_data import load_csv

df = load_csv("formula1DataEngineeringDataset.csv")
print(df.head())