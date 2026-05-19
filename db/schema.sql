PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_hospital (
    hospital_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hospital_name TEXT NOT NULL,
    location TEXT NOT NULL,
    UNIQUE(hospital_name, location)
);

CREATE TABLE IF NOT EXISTS dim_service (
    service_id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name TEXT NOT NULL,
    category TEXT NOT NULL,
    UNIQUE(service_name, category)
);

CREATE TABLE IF NOT EXISTS fact_service_prices (
    price_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hospital_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    price_npr INTEGER NOT NULL,
    date TEXT NOT NULL,
    FOREIGN KEY(hospital_id) REFERENCES dim_hospital(hospital_id),
    FOREIGN KEY(service_id) REFERENCES dim_service(service_id)
);
