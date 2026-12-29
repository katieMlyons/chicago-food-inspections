import logging

import requests

API_URL = "https://data.cityofchicago.org/resource/4ijn-s7e5.json"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def fetch_updated_inspections(
    last_updated,
    page_size=1000
):
    all_records = []
    offset = 0

    while True:
        params = {
            "$limit": page_size,
            "$offset": offset,
            "$order": ":updated_at ASC, :id ASC",
            "$where": f":updated_at >= '{last_updated}'",
            "$select": "*, :id, :created_at, :updated_at"
        }

        logger.info(f"Requesting records at offset {offset}")

        response = requests.get(
            API_URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        page_records = response.json()

        all_records.extend(page_records)

        logger.info(f"Retrieved {len(page_records)} records")

        if len(page_records) < page_size:
            break

        offset += page_size

    logger.info(f"Total retrieved: {len(all_records)}")

    return all_records