import json
from pathlib import Path

CHECKPOINT_PATH = Path("data/raw/checkpoint.json")


def load_checkpoint(path=CHECKPOINT_PATH):
    if not path.exists():
        return "2026-12-28T00:00:00Z"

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

    latest_timestamp = max(
        record[":updated_at"]
        for record in records
        if record.get(":updated_at")
    )

    save_checkpoint(latest_timestamp)
    return latest_timestamp