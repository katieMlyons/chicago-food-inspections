from python.ingestion.validation import parse_timestamp, validate_batch


def validate_existing_records(records):

    seen_ids = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise TypeError(
                f"Existing record at index {index} is not a dictionary"
            )
        if "inspection_id" not in record:
            raise ValueError(
                f"Existing record at index {index} is missing inspection_id"
            )
        
        inspection_id = record["inspection_id"]
        if not isinstance(inspection_id, str):
            raise TypeError(
                f"Existing record at index {index} has a non-string inspection_id"
            )
        if not inspection_id.strip():
            raise ValueError(
                f"Existing record at index {index} has a blank inspection_id"
            )
        if inspection_id != inspection_id.strip():
            raise ValueError(
                f"Existing record at index {index} has whitespace around inspection_id"
            )

        if inspection_id in seen_ids:
            raise ValueError(
                f"Existing records contain duplicate inspection_id: {inspection_id}"
            )

        seen_ids.add(inspection_id)

        if ":updated_at" not in record:
            raise ValueError(
                f"Existing record at index {index} is missing :updated_at"
            )
        updated_at = record[":updated_at"]
        if not isinstance(updated_at, str):
            raise TypeError(
                f"Existing record at index {index} has a non-string :updated_at"
            )
        try:
            parse_timestamp(updated_at)
        except ValueError as exc:
            raise ValueError(
            f"Existing record at index {index} has an invalid :updated_at"
        ) from exc

def upsert_records(existing_records, incoming_records):
    validate_existing_records(existing_records)

    validation_errors = validate_batch(incoming_records)

    if validation_errors:
        raise ValueError(
            f"Incoming records failed validation: {validation_errors}"
        )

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
        
        existing_timestamp = parse_timestamp(
            records_by_id[inspection_id][":updated_at"]
            )

        incoming_timestamp = parse_timestamp(
            record[":updated_at"]
        )

        if incoming_timestamp > existing_timestamp:
            records_by_id[inspection_id] = record
            updated+=1
        else:
            skipped+=1

    return list(records_by_id.values()), inserted, updated, skipped