from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup

logger = logging.getLogger("hospital_scraper.parser")

PRICE_PATTERN = re.compile(r"(\d+[\d,]*\.?\d*)")

CATEGORY_MAP = {
    "consult": "Consultation",
    "clinic": "Consultation",
    "opd": "Consultation",
    "general": "Consultation",
    "lab": "Lab",
    "test": "Lab",
    "imaging": "Imaging",
    "x-ray": "Imaging",
    "xray": "Imaging",
    "ct": "Imaging",
    "mri": "Imaging",
    "surgery": "Surgery",
    "operation": "Surgery",
    "cardio": "Cardiology",
    "dental": "Dental",
    "ultrasound": "Imaging",
}

SERVICE_NORMALIZATION = {
    r"\bconsult(?:ation|ing)?\b": "Consultation",
    r"\bopd\b": "Outpatient Consultation",
    r"\bblood test\b": "Blood Test",
    r"\bblood sugar\b": "Blood Sugar Test",
    r"\bblood glucose\b": "Blood Glucose Test",
    r"\bcbc\b": "CBC",
    r"\bct scan\b": "CT Scan",
    r"\bmri\b": "MRI",
    r"\bappendectomy\b": "Appendectomy",
    r"\becg\b": "ECG",
    r"\bultrasound\b": "Ultrasound",
    r"\bx-ray\b": "X-Ray",
    r"\bxray\b": "X-Ray",
}


def normalize_text(value: Optional[str]) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value.strip())


def parse_price(value: Optional[str]) -> Optional[int]:
    if not value:
        return None
    cleaned = normalize_text(value)
    cleaned = re.sub(r"(?i)(rs\.?|npr\.?|rupees|nrs|tk|\u20b9|/-|,)", "", cleaned)
    match = PRICE_PATTERN.search(cleaned)
    if not match:
        return None
    try:
        return int(round(float(match.group(1))))
    except ValueError:
        return None


def standardize_service_name(raw: Optional[str]) -> str:
    if not raw:
        return ""
    normalized = normalize_text(raw)
    normalized = re.sub(r"\s*-\s*", " - ", normalized)
    normalized = re.sub(r"\b(fee|cost|charge|price)\b", "", normalized, flags=re.I)
    normalized = normalize_text(normalized)
    lowered = normalized.lower()
    for pattern, replacement in SERVICE_NORMALIZATION.items():
        if re.search(pattern, lowered):
            return replacement
    return normalized.title()


def standardize_category(raw: Optional[str], fallback: Optional[str] = None) -> str:
    if raw:
        text = normalize_text(raw).lower()
        for key, value in CATEGORY_MAP.items():
            if key in text:
                return value
    if fallback:
        return standardize_category(fallback, None)
    return "Other"


def _text_for_tag(tag: Any) -> str:
    return normalize_text(tag.get_text(separator=" ")) if tag else ""


def extract_rows_from_table(table: Any) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    headers = [normalize_text(th.get_text()).lower() for th in table.find_all("th")]
    if not headers:
        return rows

    header_map = {}
    for index, value in enumerate(headers):
        if "service" in value or "procedure" in value or "item" in value:
            header_map["service"] = index
        elif "category" in value or "type" in value:
            header_map["category"] = index
        elif "price" in value or "fee" in value or "cost" in value:
            header_map["price"] = index

    if "service" not in header_map or "price" not in header_map:
        return rows

    for tr in table.find_all("tr"):
        cells = [normalize_text(td.get_text()) for td in tr.find_all(["td", "th"])]
        if len(cells) <= max(header_map["service"], header_map["price"]):
            continue
        if all(cell.lower() in headers for cell in cells if cell):
            continue
        service_name = cells[header_map["service"]]
        price = cells[header_map["price"]]
        category = cells[header_map["category"]] if header_map.get("category") is not None and header_map["category"] < len(cells) else ""
        if service_name and price:
            rows.append({"service_name": service_name, "category": category, "price": price})
    return rows


def extract_rows_from_list(list_tag: Any) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for li in list_tag.find_all("li"):
        text = normalize_text(li.get_text(separator=" "))
        if not text:
            continue

        price_match = PRICE_PATTERN.search(text)
        if not price_match:
            continue

        service_match = re.search(
            r"(?:Service|Procedure|Test|Item)[:\s]*([A-Za-z0-9\s\-/\(\)]+?)(?=\s*(?:Category|Type|Price|Fee|Cost|$))",
            text,
            re.I,
        )
        service_name = normalize_text(service_match.group(1)) if service_match else normalize_text(re.split(r"(?:Price|Fee|Cost|Category|Type)", text)[0])

        category_match = re.search(r"(?:Category|Type|Department)[:\s]*([A-Za-z0-9\s\-/]+)", text, re.I)
        category = normalize_text(category_match.group(1)) if category_match else ""

        price = price_match.group(0)
        if service_name and price:
            rows.append({"service_name": service_name, "category": category, "price": price})
    return rows


def extract_rows_from_cards(soup: BeautifulSoup) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    card_containers = soup.find_all("div", class_=re.compile(r"(card|fare|item|service)", re.I))
    for card in card_containers:
        text = _text_for_tag(card)
        if not text:
            continue
        price_match = PRICE_PATTERN.search(text)
        if not price_match:
            continue
        service_name = ""
        category = ""
        for label in ["service", "procedure", "test", "package"]:
            node = card.find(string=re.compile(label, re.I))
            if node:
                service_name = normalize_text(node.parent.get_text())
                break
        if not service_name:
            service_name = text.split(" ")[0]
        category_node = card.find(string=re.compile(r"lab|consult|imaging|surgery|cardio|dental", re.I))
        if category_node:
            category = normalize_text(category_node)
        price = price_match.group(0)
        rows.append({"service_name": service_name, "category": category, "price": price})
    return rows


def extract_hospital_metadata(soup: BeautifulSoup, hospital_name: str, hospital_location: str) -> Dict[str, str]:
    name = normalize_text(hospital_name) if hospital_name else normalize_text(soup.title.string if soup.title else "")
    location = normalize_text(hospital_location)

    if not location:
        for label in ["Location", "City", "Area", "District"]:
            node = soup.find(string=re.compile(fr"{label}", re.I))
            if node:
                text = normalize_text(node if isinstance(node, str) else node.get_text())
                location_match = re.search(rf"(?:{label})[:\s]*([A-Za-z0-9\s,.-]+)", text, re.I)
                if location_match:
                    location = normalize_text(location_match.group(1))
                    break

    return {
        "hospital_name": name or "Unknown",
        "location": location or "Unknown",
    }


def parse_hospital_page(html: str, hospital_name: str, hospital_location: str) -> List[Dict[str, Any]]:
    """Parse a hospital HTML page and return raw pricing records."""
    soup = BeautifulSoup(html, "html.parser")
    metadata = extract_hospital_metadata(soup, hospital_name, hospital_location)
    rows: List[Dict[str, Any]] = []

    for table in soup.find_all("table"):
        rows.extend(extract_rows_from_table(table))
    for list_tag in soup.find_all(["ul", "ol"]):
        rows.extend(extract_rows_from_list(list_tag))
    rows.extend(extract_rows_from_cards(soup))

    records: List[Dict[str, Any]] = []
    for raw in rows:
        price_npr = parse_price(raw.get("price"))
        if price_npr is None:
            logger.warning("Unable to parse price for %s at %s", raw.get("service_name"), metadata["hospital_name"])
            continue
        service_name = standardize_service_name(raw.get("service_name"))
        if not service_name:
            continue
        category = standardize_category(raw.get("category"), raw.get("service_name"))
        records.append(
            {
                "hospital_name": metadata["hospital_name"],
                "location": metadata["location"],
                "service_name": service_name,
                "category": category,
                "price_npr": price_npr,
            }
        )
    logger.info("Parsed %s records from %s", len(records), metadata["hospital_name"])
    return records
