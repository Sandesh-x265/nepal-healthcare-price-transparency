from pathlib import Path

from etl.extract import extract_hospitals, extract_services, extract_service_pricing
from etl.generate_raw_data import main as generate_raw_data
from etl.load import get_engine, initialize_database, load_dimensional_data
from etl.transform import build_dimensional_model, save_processed_data
from config import DATABASE_PATH, PROCESSED_DATA_DIR, RAW_DATA_DIR


def run_pipeline() -> None:
    if not (RAW_DATA_DIR / "hospitals.csv").exists():
        generate_raw_data()

    hospitals = extract_hospitals()
    services = extract_services()
    pricing = extract_service_pricing()

    dim_hospital, dim_service, fact = build_dimensional_model(hospitals, services, pricing)
    save_processed_data(dim_hospital, dim_service, fact, PROCESSED_DATA_DIR)

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    engine = get_engine()
    initialize_database(engine)
    load_dimensional_data(engine, dim_hospital, dim_service, fact)


if __name__ == "__main__":
    run_pipeline()
