import json
import pandas as pd
from pathlib import Path

from src.data_process.config import PROJECT_ROOT

#PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILE_PATH = PROJECT_ROOT / "data" / "interview_dataset.json"


'''
loading json file from data process step
'''
def load_data():
    with open(FILE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    df = pd.DataFrame(data)
    return df
