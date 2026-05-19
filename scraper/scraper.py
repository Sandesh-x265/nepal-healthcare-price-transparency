from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union

import pandas as pd
import requests

try:
    from scraper.parser import parse_hospital_page
except ImportError:
    from parser import parse_hospital_page

Record = Dict[str, Any]

ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_SAMPLE_DIR = ROOT_DIR / "scraper" / "sample_html"
OUTPUT_DIR = ROOT_DIR / "data" / "raw"
LOG_PATH = ROOT_DIR / "logs" / "scraper.log"


def setup_logger(log_path: Path = LOG_PATH) -> logging.Logger:
    logger = logging.getLogger("healthcare_scraper")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_path, encoding="utf-8")
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


logger = setup_logger()


def fetch_html(source: Union[str, Path]) -> Optional[str]:
    source_path = Path(source)
    if source_path.exists() and source_path.suffix in {".html", ".htm"}:
        return source_path.read_text(encoding="utf-8")

    source_text = str(source).strip()
    if source_text.lower().startswith("http"):
        try:
            response = requests.get(source_text, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()
            return response.text
        except requests.RequestException as exc:
            logger.error("Failed to fetch %s: %s", source_text, exc)
            return None

    logger.error("Source %s was not found or unsupported", source_text)
    return None


def generate_mock_hospital_pages(output_dir: Path) -> List[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    sample_pages = {
        "annapurna_health_center.html": """
<!DOCTYPE html>
<html>
<head><title>Annapurna Health Center</title></head>
<body>
<h1>Annapurna Health Center</h1>
<p>Location: Kathmandu</p>
<table>
<thead><tr><th>Service</th><th>Category</th><th>Price</th></tr></thead>
<tbody>
<tr><td>General Consultation</td><td>Consultation</td><td>Rs. 600</td></tr>
<tr><td>Blood Test - CBC</td><td>Lab</td><td>NPR 450</td></tr>
<tr><td>MRI Scan</td><td>Imaging</td><td>Rs. 12,500</td></tr>
</tbody>
</table>
</body>
</html>
""",
        "mountain_medical_hospital.html": """
<!DOCTYPE html>
<html>
<body>
<h2>Mountain Medical Hospital</h2>
<div>City: Bhaktapur</div>
<ul>
<li><strong>Service:</strong> General consult<br><strong>Price:</strong> 500 NPR</li>
<li><strong>Service:</strong> Dental Cleaning<br><strong>Category:</strong> Dental<br><strong>Fee:</strong> Rs 1,200</li>
<li><strong>Service:</strong> Chest X-ray<br><strong>Price:</strong> 850</li>
</ul>
</body>
</html>
""",
        "pashupati_clinic.html": """
<!DOCTYPE html>
<html>
<body>
<div class="header"><h1>Pashupati Clinic</h1><span>Area: Lalitpur</span></div>
<div class="service-card">
 <div><span class="label">Procedure</span>: ECG</div>
 <div><span>Type:</span> Cardiology</div>
 <div><span>Cost:</span> Rs. 900</div>
</div>
<div class="service-card">
 <div><span class="label">Procedure</span>: Ultrasound</div>
 <div><span>Cost:</span> NPR 1,400</div>
</div>
</body>
</html>
""",
        "nagmati_laboratory.html": """
<!DOCTYPE html>
<html>
<head><title>Nagmati Laboratory</title></head>
<body>
<h1>Nagmati Laboratory</h1>
<p>District: Lalitpur</p>
<table>
<tr><th>Item</th><th>Fee</th></tr>
<tr><td>Blood Glucose Test</td><td>Rs.550</td></tr>
<tr><td>Urine Analysis</td><td>Rs 300</td></tr>
<tr><td>ECG</td><td>NPR 1,000</td></tr>
</table>
</body>
</html>
""",
        "gorkha_surgery_center.html": """
<!DOCTYPE html>
<html>
<body>
<h1>Gorkha Surgery Center</h1>
<p>Location: Pokhara</p>
<div class="pricing">
 <div class="row"><span class="service">Appendectomy</span><span class="category">Surgery</span><span class="price">Rs. 45,000</span></div>
 <div class="row"><span class="service">Consultation Fee</span><span class="price">650</span></div>
 <div class="row"><span class="service">CT Scan</span><span class="price">NPR 8,000</span></div>
</div>
</body>
</html>
""",
    }

    generated_paths: List[Path] = []
    for filename, content in sample_pages.items():
        path = output_dir / filename
        path.write_text(content, encoding="utf-8")
        generated_paths.append(path)
    logger.info("Generated %d mock hospital HTML pages in %s", len(generated_paths), output_dir)
    return generated_paths


def collect_sources(source_dir: Path = DEFAULT_SAMPLE_DIR) -> List[Path]:
    if not source_dir.exists():
        return generate_mock_hospital_pages(source_dir)

    html_files = sorted(source_dir.glob("*.html"))
    if not html_files:
        return generate_mock_hospital_pages(source_dir)
    return html_files


def save_raw_records(records: List[Record], output_dir: Path = OUTPUT_DIR) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "hospital_prices_raw.json"
    csv_path = output_dir / "hospital_prices_raw.csv"

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    df = pd.DataFrame(records)
    df.to_csv(csv_path, index=False)
    logger.info("Saved %d records to %s and %s", len(records), json_path, csv_path)


def scrape_hospitals(sources: Optional[Iterable[Union[str, Path]]] = None) -> List[Record]:
    logger.info("Starting scraping process")
    if sources is None:
        sources = collect_sources()

    records: List[Record] = []
    for source in sources:
        source_path = Path(source)
        source_name = source_path.name if source_path.exists() else str(source)
        html = fetch_html(source)
        if not html:
            logger.error("Skipping %s because HTML content could not be loaded", source_name)
            continue

        logger.info("Processing hospital page %s", source_name)
        try:
            hospital_name = source_name.replace("_", " ").replace(".html", "").title()
            records.extend(parse_hospital_page(html, hospital_name, ""))
        except Exception as exc:
            logger.exception("Failed to parse %s: %s", source_name, exc)
    return records


def main() -> None:
    records = scrape_hospitals()
    if records:
        save_raw_records(records)
        logger.info("Scraping completed successfully with %d records", len(records))
    else:
        logger.warning("Scraping finished but no records were extracted")


if __name__ == "__main__":
    main()
