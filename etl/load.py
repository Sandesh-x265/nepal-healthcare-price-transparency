from pathlib import Path
from typing import Dict

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config import DATABASE_URL

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "db" / "schema.sql"


def get_engine() -> Engine:
    return create_engine(DATABASE_URL, future=True)


def initialize_database(engine: Engine) -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with engine.begin() as connection:
        for statement in schema_sql.split(";"):
            statement = statement.strip()
            if not statement:
                continue
            connection.execute(text(statement))


def load_dimensional_data(
    engine: Engine,
    dim_hospital,
    dim_service,
    fact,
) -> None:
    with engine.begin() as connection:
        connection.execute(text("DELETE FROM fact_service_prices"))
        connection.execute(text("DELETE FROM dim_service"))
        connection.execute(text("DELETE FROM dim_hospital"))

        for row in dim_hospital.to_dict(orient="records"):
            connection.execute(
                text(
                    "INSERT INTO dim_hospital (hospital_name, location) VALUES (:hospital_name, :location)"
                ),
                row,
            )

        for row in dim_service.to_dict(orient="records"):
            connection.execute(
                text(
                    "INSERT INTO dim_service (service_name, category) VALUES (:service_name, :category)"
                ),
                row,
            )

        hospital_rows = connection.execute(text("SELECT hospital_id, hospital_name FROM dim_hospital")).mappings().all()
        service_rows = connection.execute(text("SELECT service_id, service_name FROM dim_service")).mappings().all()

        hospital_map = {row["hospital_name"]: row["hospital_id"] for row in hospital_rows}
        service_map = {row["service_name"]: row["service_id"] for row in service_rows}

        for row in fact.to_dict(orient="records"):
            hospital_id = hospital_map.get(row["hospital_name"])
            service_id = service_map.get(row["service_name"])
            if hospital_id is None or service_id is None:
                continue
            connection.execute(
                text(
                    "INSERT INTO fact_service_prices (hospital_id, service_id, price_npr, date)"
                    " VALUES (:hospital_id, :service_id, :price_npr, :date)"
                ),
                {
                    "hospital_id": hospital_id,
                    "service_id": service_id,
                    "price_npr": int(row["price_npr"]),
                    "date": row["date"],
                },
            )
