import json
import logging

from python.ingestion.checkpoint import load_checkpoint, save_checkpoint
from python.ingestion.config import INSPECTIONS_PATH
from python.ingestion.fetch_inspections import fetch_updated_inspections
from python.ingestion.overlap_window import get_incremental_start
from python.ingestion.upsert import upsert_records
from python.ingestion.validation import parse_timestamp, validate_batch

DATA_PATH = INSPECTIONS_PATH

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

    validation_errors = validate_batch(incoming_records)

    if validation_errors:
        for error in validation_errors:
            logger.error(error)
        
        raise ValueError(
            f"Pipeline stopped: {len(validation_errors)} validation errors found."
        )

    logger.info("All incoming records passed validation")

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
    
    latest_timestamp = max(
        parse_timestamp(record[":updated_at"])
        for record in incoming_records
    )

    latest_timestamp = latest_timestamp.isoformat().replace("+00:00", "Z")

    # 6. persist merged records
    save_data(merged_records)

    # 7. advance checkpoint only after successful save
    save_checkpoint(latest_timestamp)

    logger.info("Checkpoint advanced to %s", latest_timestamp)
    logger.info("Pipeline completed successfully")

if __name__ == "__main__":
    run_pipeline()