from pathlib import Path
from typing import Tuple
import re

import pandas as pd

from config import PROCESSED_DATA_DIR


def normalize_text(value: object) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def normalize_price(value: object) -> int:
    if pd.isna(value):
        raise ValueError("Missing price")

    text = normalize_text(value)
    text = re.sub(r"(?i)(rs\.?|npr\.?|rupees|₹)", "", text)
    text = re.sub(r"[,/\s]+", "", text)
    if not text:
        raise ValueError("Empty price")

    return int(float(text))


def clean_hospitals(hospitals: pd.DataFrame) -> pd.DataFrame:
    hospitals = hospitals.copy()
    hospitals["hospital_name"] = hospitals["hospital_name"].apply(normalize_text)
    hospitals["location"] = hospitals["location"].apply(normalize_text)
    hospitals = hospitals[hospitals["hospital_name"] != ""].drop_duplicates()
    return hospitals.reset_index(drop=True)


def clean_services(services: pd.DataFrame) -> pd.DataFrame:
    services = services.copy()
    services["service_name"] = services["service_name"].apply(normalize_text)
    services["category"] = services["category"].apply(normalize_text)
    services = services[services["service_name"] != ""].drop_duplicates()
    return services.reset_index(drop=True)


def clean_service_pricing(pricing: pd.DataFrame) -> pd.DataFrame:
    pricing = pricing.copy()
    pricing["hospital_name"] = pricing["hospital_name"].apply(normalize_text)
    pricing["service_name"] = pricing["service_name"].apply(normalize_text)
    pricing["price_npr"] = pricing["price"].apply(normalize_price)
    pricing["date"] = pd.to_datetime(pricing["date"], errors="coerce")
    pricing = pricing.dropna(subset=["hospital_name", "service_name", "price_npr", "date"])
    pricing = pricing.drop_duplicates(subset=["hospital_name", "service_name", "price_npr", "date"])
    return pricing


def build_dimensional_model(
    hospitals: pd.DataFrame,
    services: pd.DataFrame,
    pricing: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    hospitals = clean_hospitals(hospitals)
    services = clean_services(services)
    pricing = clean_service_pricing(pricing)

    dim_hospital = hospitals.copy()
    dim_service = services.copy()

    fact = pricing.merge(dim_hospital, on="hospital_name", how="left")
    fact = fact.merge(dim_service, on="service_name", how="left")
    fact = fact[~fact["location"].isna()]

    fact = fact[["hospital_name", "service_name", "category", "location", "price_npr", "date"]]
    fact["date"] = fact["date"].dt.strftime("%Y-%m-%d")

    if fact.empty:
        raise ValueError("No valid fact records after transformation")

    return dim_hospital, dim_service, fact


def save_processed_data(
    dim_hospital: pd.DataFrame,
    dim_service: pd.DataFrame,
    fact: pd.DataFrame,
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    dim_hospital.to_csv(output_dir / "dim_hospital.csv", index=False)
    dim_service.to_csv(output_dir / "dim_service.csv", index=False)
    fact.to_csv(output_dir / "fact_service_prices.csv", index=False)
