from datetime import UTC, datetime, timezone

from python.ingestion.validation import parse_timestamp, validate_batch, validate_record


def make_valid_record():
    return {
        "inspection_id": "123456",
        ":updated_at": "2026-12-29T10:06:10.965Z"
    }


def test_valid_record_returns_no_errors():
    record = make_valid_record()

    assert validate_record(record) == []


def test_missing_inspection_id():
    record = make_valid_record()
    del record["inspection_id"]

    errors = validate_record(record)

    assert "Missing inspection_id" in errors


def test_missing_updated_at():
    record = make_valid_record()
    del record[":updated_at"]

    errors = validate_record(record)

    assert "Missing :updated_at" in errors


def test_invalid_updated_at():
    record = make_valid_record()
    record[":updated_at"] = "not-a-timestamp"

    errors = validate_record(record)

    assert "Invalid :updated_at format" in errors


def test_parse_timestamp_converts_to_utc():
    result = parse_timestamp("2026-12-29T04:00:00-06:00")

    assert result == datetime(
        2026, 12, 29, 10, 0, 0, tzinfo=UTC
    )


def test_parse_timestamp_handles_z_suffix():
    result = parse_timestamp("2026-12-29T10:00:00Z")

    assert result == datetime(
        2026, 12, 29, 10, 0, 0, tzinfo=UTC
    )


def test_parse_timestamp_rejects_missing_timezone():
    import pytest

    with pytest.raises(ValueError):
        parse_timestamp("2026-12-29T10:00:00")


def test_timestamp_without_timezone():
    record = make_valid_record()
    record[":updated_at"] = "2026-12-29T10:06:10"

    errors = validate_record(record)

    assert ":updated_at must include a timezone" in errors


def test_non_string_inspection_id():
    record = make_valid_record()
    record["inspection_id"] = 123456

    errors = validate_record(record)

    assert "Non-string inspection_id" in errors


def test_valid_batch_returns_no_errors():
    records = [
        {
            "inspection_id": "123",
            ":updated_at": "2026-12-29T10:00:00Z"
        },
        {
            "inspection_id": "456",
            ":updated_at": "2026-12-29T11:00:00Z"
        }
    ]

    assert validate_batch(records) == []


def test_duplicate_inspection_ids():
    records = [
        {
            "inspection_id": "123",
            ":updated_at": "2026-12-29T10:00:00Z"
        },
        {
            "inspection_id": "123",
            ":updated_at": "2026-12-29T11:00:00Z"
        }
    ]

    errors = validate_batch(records)

    assert "Duplicate inspection_id: 123" in errors


def test_batch_reports_invalid_record():
    records = [
        {
            "inspection_id": "123",
            ":updated_at": "2026-12-29T10:00:00Z"
        },
        {
            "inspection_id": "",
            ":updated_at": "2026-12-29T11:00:00Z"
        }
    ]

    errors = validate_batch(records)

    assert any("Record 1: Blank inspection_id" in error for error in errors)