import json
from datetime import datetime
from pathlib import Path

output_path = Path("data/raw/inspections.json")

with output_path.open("r", encoding="utf-8") as file:
    existing_records = json.load(file)

# Index records by inspection_id
records_by_id = {
    record["inspection_id"]: record
    for record in existing_records
}

#print("Existing records:", len(records_by_id))

def upsert_records(existing_records, incoming_records):
    records_by_id = {
        record["inspection_id"]: record
        for record in existing_records
    }

    inserted=0
    updated=0
    skipped=0

    for record in incoming_records:
        inspection_id = record["inspection_id"]

        if inspection_id not in records_by_id:
            records_by_id[inspection_id] = record
            inserted+=1
            continue
        
        existing_timestamp = datetime.fromisoformat(
            records_by_id[inspection_id][":updated_at"]
        )

        incoming_timestamp = datetime.fromisoformat(
            record[":updated_at"]
        )

        if incoming_timestamp > existing_timestamp:
            records_by_id[inspection_id] = record
            updated+=1
        else:
            skipped+=1

    return list(records_by_id.values()), inserted, updated, skipped