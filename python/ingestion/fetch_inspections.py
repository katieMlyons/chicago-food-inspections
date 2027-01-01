import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from python.ingestion.config import API_URL, PAGE_SIZE, REQUEST_TIMEOUT

#logging.basicConfig(
#    level=logging.INFO,
#    format="%(asctime)s - %(levelname)s - %(message)s"
#)

logger = logging.getLogger(__name__)

def create_api_session():
    retry_strategy = Retry(
        total=5,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session = requests.Session()
    session.mount("https://", adapter)

    return session


def fetch_inspections(start_date, page_size=PAGE_SIZE):

    all_records = []
    offset = 0

    with create_api_session() as session:
        while True:
            params = {
                "$limit": page_size,
                "$offset": offset,
                "$order": ":id ASC",
                "$where": f"inspection_date >= '{start_date}'",
                "$select": "*, :id, :created_at, :updated_at"
            }

            response = session.get(
                API_URL,
                params=params,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            page_records = response.json()

            all_records.extend(page_records)

            logger.info("Retrieved %s records", len(all_records))

            if len(page_records) < page_size:
                break

            offset += page_size
    logger.info("Total retrieved: %s", len(all_records))
    return all_records


def fetch_updated_inspections(
    last_updated,
    page_size=PAGE_SIZE
):
    all_records = []
    offset = 0

    with create_api_session() as session:
        while True:
            params = {
                "$limit": page_size,
                "$offset": offset,
                "$order": ":updated_at ASC, :id ASC",
                "$where": f":updated_at >= '{last_updated}'",
                "$select": "*, :id, :created_at, :updated_at"
            }

            logger.info("Requesting records at offset %s", offset)

            response = session.get(
                API_URL,
                params=params,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            page_records = response.json()

            all_records.extend(page_records)

            logger.info("Retrieved %s records", len(page_records))

            if len(page_records) < page_size:
                break

            offset += page_size

    logger.info("Total retrieved: %s", len(all_records))

    return all_records