import json

from python.ingestion.config import CHECKPOINT_PATH
from python.ingestion.validation import parse_timestamp


def load_checkpoint(path=CHECKPOINT_PATH):
    if not path.exists():
        raise FileNotFoundError(f"Checkpoint file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        checkpoint = json.load(file)

    return checkpoint["last_updated"]

def save_checkpoint(timestamp, path=CHECKPOINT_PATH):
    checkpoint = {
        "last_updated": timestamp
    }

    temp_path = path.with_suffix(".json.tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(checkpoint, file, indent=2)

    temp_path.replace(path)

def initialize_checkpoint(records):
    if not records:
        raise ValueError("Cannot initialize checkpoint with no records.")

    timestamps = []

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise TypeError(f"Record {index} is not a dictionary.")

        if ":updated_at" not in record:
            raise ValueError(f"Record {index} is missing :updated_at field.")
        try:
            timestamp = parse_timestamp(record[":updated_at"])
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Record at index {index} has an invalid :updated_at."
            ) from exc

        timestamps.append(timestamp)

    latest_timestamp = max(timestamps)
    latest_timestamp = latest_timestamp.isoformat().replace("+00:00", "Z")

    save_checkpoint(latest_timestamp)
    return latest_timestamp