import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


def load_locations():
    path = os.path.join(DATA_DIR, "locations.csv")
    return pd.read_csv(path)



def load_travel_edges():
    path = os.path.join(DATA_DIR, "travel_edges.csv")
    return pd.read_csv(path)

