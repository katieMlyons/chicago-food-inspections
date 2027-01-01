from datetime import datetime, timezone, UTC

def validate_record(record):
    errors = []

    inspection_id = record.get("inspection_id")
    if inspection_id is None:
        errors.append("Missing inspection_id")
    elif not isinstance(inspection_id, str):  # noqa: SIM114
        errors.append("Non-string inspection_id")
    elif not inspection_id.strip():
        errors.append("Blank inspection_id")
    
    updated_at = record.get(":updated_at")

    if updated_at is None:
        errors.append("Missing :updated_at")
    elif not isinstance(updated_at, str):
        errors.append("Non-string :updated_at")
    else:
        try:
            parse_timestamp(record.get(":updated_at"))
        except ValueError:
            try:
                datetime.fromisoformat(
                updated_at.replace("Z", "+00:00")
                )

                errors.append(":updated_at must include a timezone")

            except ValueError:
                errors.append("Invalid :updated_at format")

    return errors


def validate_batch(records):
    errors = []
    seen_ids =set()

    for index, record in enumerate(records):
        record_errors = validate_record(record)

        for error in record_errors:
            errors.append(f"Record {index}: {error}")
        
        inspection_id = record.get("inspection_id")

        if isinstance(inspection_id, str) and inspection_id.strip():  # noqa: SIM102
            if inspection_id in seen_ids:
                errors.append(f"Duplicate inspection_id: {inspection_id}")
            else:
                seen_ids.add(inspection_id)

    return errors

def parse_timestamp(value):
    timestamp = datetime.fromisoformat(
        value.replace("Z", "+00:00")  # noqa: FURB162
    )

    if timestamp.tzinfo is None:
        raise ValueError("Timestamp must include a timezone")

    return timestamp.astimezone(UTC)