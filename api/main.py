from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import logging

from config import DATABASE_URL

# App init
app = FastAPI(title="Nepal Healthcare Price Transparency API")

engine = None
logger = logging.getLogger(__name__)


# Startup (safe engine init)
@app.on_event("startup")
def startup():
    global engine
    engine = create_engine(DATABASE_URL, future=True)


# DB helper
def fetch_rows(query: str, params: dict = None):
    if engine is None:
        raise HTTPException(status_code=500, detail="Database not initialized")

    try:
        with engine.connect() as connection:
            result = connection.execute(text(query), params or {})
            return result.mappings().all()
    except SQLAlchemyError as e:
        logger.error(f"Database error: {e}")
        raise HTTPException(status_code=500, detail="Database error")


# -----------------------
# Health check
# -----------------------
@app.get("/health")
def health_check():
    return {"status": "ok"}


# Hospitals
@app.get("/hospitals")
def get_hospitals():
    query = """
        SELECT hospital_id, hospital_name, location
        FROM dim_hospital
        ORDER BY hospital_name
    """
    return {"hospitals": fetch_rows(query)}


# -----------------------
# Services
# -----------------------
@app.get("/services")
def get_services():
    query = """
        SELECT service_id, service_name, category
        FROM dim_service
        ORDER BY service_name
    """
    return {"services": fetch_rows(query)}


# Prices
@app.get("/prices")
def get_prices(service_name: str = Query(None)):
    query = """
        SELECT h.hospital_name, s.service_name, s.category, p.price_npr, p.date
        FROM fact_service_prices p
        JOIN dim_hospital h ON p.hospital_id = h.hospital_id
        JOIN dim_service s ON p.service_id = s.service_id
    """

    params = {}

    if service_name:
        query += " WHERE LOWER(s.service_name) LIKE :service_name"
        params["service_name"] = f"%{service_name.lower()}%"

    return {"prices": fetch_rows(query, params)}


# Cheapest (fixed logic)
@app.get("/cheapest")
def get_cheapest(service_name: str = Query(None)):
    query = """
        SELECT DISTINCT ON (s.service_id)
            s.service_name,
            s.category,
            h.hospital_name,
            p.price_npr,
            p.date
        FROM fact_service_prices p
        JOIN dim_service s ON p.service_id = s.service_id
        JOIN dim_hospital h ON p.hospital_id = h.hospital_id
    """

    params = {}

    if service_name:
        query += " WHERE LOWER(s.service_name) LIKE :service_name"
        params["service_name"] = f"%{service_name.lower()}%"

    query += " ORDER BY s.service_id, p.price_npr ASC"

    return {"cheapest": fetch_rows(query, params)}


# Compare hospitals (fixed safety)

@app.get("/compare")
def compare_hospitals(
    hospitals: str = Query(..., description="Comma-separated hospital names")
):
    hospital_list = [h.strip() for h in hospitals.split(",") if h.strip()]

    if not hospital_list:
        raise HTTPException(status_code=400, detail="Provide at least one hospital")

    query = """
        SELECT h.hospital_name, s.service_name, s.category, p.price_npr, p.date
        FROM fact_service_prices p
        JOIN dim_hospital h ON p.hospital_id = h.hospital_id
        JOIN dim_service s ON p.service_id = s.service_id
        WHERE h.hospital_name = ANY(:hospital_list)
        ORDER BY h.hospital_name, s.service_name
    """

    return {
        "compare": fetch_rows(query, {"hospital_list": hospital_list})
    }