from pathlib import Path
from typing import Any

import pandas as pd

from config import RAW_DATA_DIR


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def extract_hospitals() -> pd.DataFrame:
    return read_csv(RAW_DATA_DIR / "hospitals.csv")


def extract_services() -> pd.DataFrame:
    return read_csv(RAW_DATA_DIR / "services.csv")


def extract_service_pricing() -> pd.DataFrame:
    return read_csv(RAW_DATA_DIR / "service_pricing.csv")
