import json
from pathlib import Path

import requests

API_URL = "https://data.cityofchicago.org/resource/4ijn-s7e5.json"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

params = {
    "$limit": 25
}

response = requests.get(
    API_URL,
    params=params,
    timeout=30
)

print('HTTP Status:', response.status_code)
response.raise_for_status()

records = response.json()

if not isinstance(records, list):
    raise ValueError("Expected the API to return a list of records")  # noqa: TRY004

output_file = OUTPUT_DIR / "food_inspections.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(records, file, indent=2, ensure_ascii=False)

print(f"Retrieved {len(records)} records")
print(f"Saved data to: {output_file}")