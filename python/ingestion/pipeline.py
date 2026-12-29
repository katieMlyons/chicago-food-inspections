import json
import logging
from pathlib import Path

from python.ingestion.checkpoint import load_checkpoint, save_checkpoint
from python.ingestion.fetch_inspections import fetch_updated_inspections
from python.ingestion.overlap_window import get_incremental_start
from python.ingestion.upsert import upsert_records

DATA_PATH = Path("data/raw/inspections.json")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def load_data():
    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_data(records):
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    temp_path = DATA_PATH.with_suffix(".json.tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=2)

    temp_path.replace(DATA_PATH)


def run_pipeline():
    logger.info("Starting Chicago food inspections pipeline")

    # 1. load checkpoint and existing data
    checkpoint = load_checkpoint()
    existing_records = load_data()

    # 2. calculate incremental start with overlap
    incremental_start = get_incremental_start(checkpoint)

    logger.info("Fetching records updated since %s", incremental_start)

    # 3.Fetch incremental records
    incoming_records = fetch_updated_inspections(incremental_start)

    logger.info("Fetched %s records", len(incoming_records))

    if not incoming_records:
        logger.info("No new or updated records found")
        return

    # 4. upsert records
    merged_records, inserted, updated, skipped = upsert_records(
        existing_records,
        incoming_records
    )

    logger.info(
        "Upsert complete: %s inserted, %s updated, %s skipped",
        inserted,
        updated,
        skipped
    )


    # 5. validate timestamps before persisting anything
    valid_timestamps = [
        record[":updated_at"]
        for record in incoming_records
        if record.get(":updated_at")
    ]

    if not valid_timestamps:
        raise ValueError(
            "Incoming records contain no valid update timestamps."
        )
    
    latest_timestamp = max(valid_timestamps)

    # 6. persist merged records
    save_data(merged_records)

    # 7. advance checkpoint only after successful save
    save_checkpoint(latest_timestamp)

    logger.info("Checkpoint advanced to %s", latest_timestamp)
    logger.info("Pipeline completed successfully")

if __name__ == "__main__":
    run_pipeline()