import csv
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

HOSPITALS = [
    {"hospital_name": "Patan Hospital", "location": "Lalitpur"},
    {"hospital_name": "Teaching Hospital", "location": "Kathmandu"},
    {"hospital_name": "Annapurna Health Center", "location": "Kathmandu"},
    {"hospital_name": "TUTH", "location": "Maharajgunj, Kathmandu"},
    {"hospital_name": "Gorkha Surgery Center", "location": "Pokhara"},
    {"hospital_name": "Nagmati Laboratory", "location": "Lalitpur"},
    {"hospital_name": "Pashupati Clinic", "location": "Lalitpur"},
]

SERVICES = [
    {"service_name": "General Consultation", "category": "Consultation"},
    {"service_name": "OPD Registration", "category": "Consultation"},
    {"service_name": "Blood Test - CBC", "category": "Lab"},
    {"service_name": "Blood Glucose Test", "category": "Lab"},
    {"service_name": "Urine Analysis", "category": "Lab"},
    {"service_name": "X-Ray", "category": "Imaging"},
    {"service_name": "CT Scan", "category": "Imaging"},
    {"service_name": "MRI Brain", "category": "Imaging"},
    {"service_name": "Appendectomy", "category": "Surgery"},
    {"service_name": "Dental Cleaning", "category": "Dental"},
    {"service_name": "ECG", "category": "Cardiology"},
    {"service_name": "Ultrasound", "category": "Imaging"},
]

PRICES = [
    {"hospital_name": "Patan Hospital", "service_name": "General OPD Consultation", "price": "Rs. 50", "date": "2026-05-01"},
    {"hospital_name": "Patan Hospital", "service_name": "Blood Test - CBC", "price": "Rs. 250", "date": "2026-05-01"},
    {"hospital_name": "Teaching Hospital", "service_name": "OPD Registration", "price": "50", "date": "2026-05-02"},
    {"hospital_name": "TUTH", "service_name": "MRI Brain", "price": "6,500 NPR", "date": "2026-05-03"},
    {"hospital_name": "Gorkha Surgery Center", "service_name": "Appendectomy", "price": "Rs. 45,000", "date": "2026-05-02"},
    {"hospital_name": "Gorkha Surgery Center", "service_name": "CT Scan", "price": "8,000 NPR", "date": "2026-05-02"},
    {"hospital_name": "Nagmati Laboratory", "service_name": "Blood Glucose Test", "price": "Rs550", "date": "2026-05-01"},
    {"hospital_name": "Nagmati Laboratory", "service_name": "Urine Analysis", "price": "Rs 300", "date": "2026-05-01"},
    {"hospital_name": "Nagmati Laboratory", "service_name": "ECG", "price": "NPR 1,000", "date": "2026-05-03"},
    {"hospital_name": "Pashupati Clinic", "service_name": "ECG", "price": "Rs. 900", "date": "2026-05-04"},
    {"hospital_name": "Pashupati Clinic", "service_name": "Ultrasound", "price": "1,400 NPR", "date": "2026-05-04"},
    {"hospital_name": "Annapurna Health Center", "service_name": "MRI Brain", "price": "Rs. 12,500", "date": "2026-05-03"},
    {"hospital_name": "Annapurna Health Center", "service_name": "General Consultation", "price": "Rs.600", "date": "2026-05-02"},
    {"hospital_name": "Teaching Hospital", "service_name": "X-Ray", "price": "Rs 1,200", "date": "2026-05-02"},
    {"hospital_name": "TUTH", "service_name": "Blood Test - CBC", "price": "250", "date": "2026-05-03"},
]


def write_csv(path: Path, headers, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    write_csv(RAW_DIR / "hospitals.csv", ["hospital_name", "location"], HOSPITALS)
    write_csv(RAW_DIR / "services.csv", ["service_name", "category"], SERVICES)
    pricing_rows = [
        {**item, "price_currency": "NPR"} for item in PRICES
    ]
    write_csv(RAW_DIR / "service_pricing.csv", ["hospital_name", "service_name", "price", "price_currency", "date"], pricing_rows)
    print(f"Generated raw data in {RAW_DIR}")


if __name__ == "__main__":
    main()
