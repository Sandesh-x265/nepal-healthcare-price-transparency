# Nepal Healthcare Price Transparency Data Engineering Project

This repository implements an end-to-end data engineering pipeline for Nepal healthcare pricing data. The system ingests raw data, transforms it into a dimensional model, loads it into a relational database, and exposes it through API and dashboard layers.

## Project structure

- `data/raw/` - raw ingestion datasets and generated sample data
- `data/processed/` - cleaned dimension and fact CSVs produced by ETL
- `etl/` - extract, transform, load implementation and pipeline orchestration
- `db/` - database schema and connection utilities
- `api/` - FastAPI service exposing query endpoints
- `dashboard/` - Streamlit dashboard for interactive visualization
- `utils/` - shared utilities such as logger configuration
- `config.py` - centralized environment and path configuration
- `requirements.txt` - Python dependencies

## Running locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Generate raw sample data (optional):
   ```bash
   python etl/generate_raw_data.py
   ```

3. Run the ETL pipeline:
   ```bash
   python etl/pipeline.py
   ```

4. Start the FastAPI service:
   ```bash
   uvicorn api.main:app --reload
   ```

5. Open the Streamlit dashboard:
   ```bash
   streamlit run dashboard/app.py
   ```

## SQL analytics queries

The `db/analytics.sql` file contains example queries for:

- cheapest hospital per service
- average price per category
- hospital-wise price comparison
- most expensive services in Nepal

## Notes

- The database uses SQLite by default, but `DATABASE_URL` can be overridden with an environment variable.
- The ETL pipeline saves cleaned CSV outputs to `data/processed/` and loads data into `db/healthcare.db`.
