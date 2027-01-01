import pytest

from python.ingestion.upsert import upsert_records


def make_record(inspection_id, name, updated_at):
    return {
        "inspection_id": inspection_id,
        "dba_name": name,
        ":updated_at": updated_at
    }


def test_insert_new_record():
    existing = [
        make_record("100", "Restaurant A", "2026-12-29T10:00:00Z")
    ]

    incoming = [
        make_record("200", "Restaurant B", "2026-12-29T11:00:00Z")
    ]

    merged, inserted, updated, skipped = upsert_records(existing, incoming)

    assert inserted == 1
    assert updated == 0
    assert skipped == 0
    assert len(merged) == 2


def test_update_existing_record_with_newer_timestamp():
    existing = [
        make_record("100", "Old Name", "2026-12-29T10:00:00Z")
    ]

    incoming = [
        make_record("100", "New Name", "2026-12-29T11:00:00Z")
    ]

    merged, inserted, updated, skipped = upsert_records(
        existing, incoming
    )

    assert inserted == 0
    assert updated == 1
    assert skipped == 0
    assert merged[0]["dba_name"] == "New Name"


def test_skip_existing_record_with_older_timestamp():
    existing = [
        make_record("100", "Current Name", "2026-12-29T11:00:00Z")
    ]

    incoming = [
        make_record("100", "Old Name", "2026-12-29T10:00:00Z")
    ]

    merged, inserted, updated, skipped = upsert_records(
        existing, incoming
    )

    assert inserted == 0
    assert updated == 0
    assert skipped == 1
    assert merged[0]["dba_name"] == "Current Name"


def test_upsert_timestamps_with_different_offsets():
    existing_records = [
        {
            "inspection_id": "123",
            "dba_name": "Original Restaurant",
            ":updated_at": "2026-12-29T10:00:00Z"
        }
    ]

    incoming_records = [
        {
            "inspection_id": "123",
            "dba_name": "Updated Restaurant",
            ":updated_at": "2026-12-29T04:00:00-06:00"
        }
    ]

    merged, inserted, updated, skipped = upsert_records(
        existing_records,
        incoming_records
    )

    assert inserted == 0
    assert updated == 0
    assert skipped == 1
    assert merged[0]["dba_name"] == "Original Restaurant"


def test_upsert_rejects_existing_record_without_inspection_id():
    existing_records = [
        {
            "dba_name": "Original Restaurant",
            ":updated_at": "2026-12-29T10:00:00Z"
        }
    ]

    incoming_records = []

    with pytest.raises(ValueError,
    match="Existing record at index 0 is missing inspection_id"):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_existing_record_with_nonstring_inspection_id():
    existing_records = [
        {
            "inspection_id": 123456,
            "dba_name": "Original Restaurant",
            ":updated_at": "2026-12-29T10:00:00Z"
        }
    ]

    incoming_records = []

    with pytest.raises(TypeError,
    match="Existing record at index 0 has a non-string inspection_id"):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_existing_record_with_blank_inspection_id():
    existing_records = [
        {
            "inspection_id": "",
            "dba_name": "Original Restaurant",
            ":updated_at": "2026-12-29T10:00:00Z"
        }
    ]

    incoming_records = []

    with pytest.raises(ValueError,
    match="Existing record at index 0 has a blank inspection_id"):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_existing_nondictionary_record():
    existing_records = [
        [
            "inspection_id", "123",
            "dba_name", "Updated Restaurant",
            ":updated_at", "2026-12-29T04:00:00-06:00"
        ]
    ]

    incoming_records = []

    with pytest.raises(TypeError,
    match="Existing record at index 0 is not a dictionary"):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_existing_duplicate_ids():
    existing_records = [
        {
            "inspection_id": "123",
            ":updated_at": "2026-12-29T10:00:00Z"
        },
        {
            "inspection_id": "123",
            ":updated_at": "2026-12-29T11:00:00Z"
        }
    ]

    incoming_records = []

    with pytest.raises(ValueError,
    match="Existing records contain duplicate inspection_id: 123"):
        upsert_records(existing_records, incoming_records)

def test_upsert_rejects_existing_record_with_missing_timestamp():
    existing_records = [
        {
            "inspection_id": "123",
            "dba_name": "Original Restaurant",
        }
    ]

    incoming_records = []

    with pytest.raises(ValueError,
    match="Existing record at index 0 is missing :updated_at"):
        upsert_records(existing_records, incoming_records)

def test_upsert_rejects_existing_record_with_nonstring_timestamp():
    existing_records = [
        {
            "inspection_id": "123",
            "dba_name": "Original Restaurant",
            ":updated_at": 2026
        }
    ]

    incoming_records = []

    with pytest.raises(TypeError,
    match="Existing record at index 0 has a non-string :updated_at"):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_existing_record_with_invalid_timestamp():
    existing_records = [
        {
            "inspection_id": "123",
            "dba_name": "Original Restaurant",
            ":updated_at": "2026-12-2T10:0"
        }
    ]

    incoming_records = []

    with pytest.raises(ValueError,
    match="Existing record at index 0 has an invalid :updated_at"):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_existing_record_with_whitespace_in_inspection_id():
    existing_records = [
        {
            "inspection_id": " 123 ",
            ":updated_at": "2026-12-29T10:00:00Z"
        }
    ]

    incoming_records = []

    with pytest.raises(
        ValueError,
        match="Existing record at index 0 has whitespace around inspection_id"
    ):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_incoming_record_without_inspection_id():
    existing_records = []

    incoming_records = [
        {
            "dba_name": "Updated Restaurant",
            ":updated_at": "2026-12-29T04:00:00-06:00"
        }
    ]

    with pytest.raises(
        ValueError
    ):
        upsert_records(existing_records, incoming_records)


def test_upsert_rejects_incoming_batch_with_duplicate_inspection_ids():
    existing_records = []

    incoming_records = [
        {
            "inspection_id": "123",
            "dba_name": "Updated Restaurant",
            ":updated_at": "2026-12-29T04:00:00-06:00"
        },
        {
            "inspection_id": "123",
            "dba_name": "Updated Restaurant",
            ":updated_at": "2026-12-29T04:00:00-06:00"
        }
    ]

    with pytest.raises(
        ValueError
    ):
        upsert_records(existing_records, incoming_records)


def test_upsert_does_not_modify_existing_records_when_incoming_validation_fails():
    existing_records = [
        {
            "inspection_id": "123",
            "dba_name": "Updated Restaurant",
            ":updated_at": "2026-12-29T04:00:00-06:00"
        }
    ]
    original_records = existing_records.copy()
    incoming_records = [
        {
            "dba_name": "Restaurant B",
            ":updated_at": "2026-12-29T04:00:00-06:00"
        }
    ]

    with pytest.raises(ValueError):
        upsert_records(existing_records, incoming_records)

    assert original_records == existing_records


def test_upsert_updates_existing_record_without_creating_duplicate():
    existing_records = [
        {
            "inspection_id": "123",
            "dba_name": "Old Restaurant",
            ":updated_at": "2026-12-29T10:00:00Z"
        }
    ]

    incoming_records = [
        {
            "inspection_id": "123",
            "dba_name": "Updated Restaurant",
            ":updated_at": "2026-12-29T11:00:00Z"
        }
    ]

    merged_records, inserted, updated, skipped = upsert_records(
        existing_records,
        incoming_records
    )

    assert len(merged_records) == 1
    assert inserted == 0
    assert updated == 1
    assert skipped == 0
    assert merged_records[0]["dba_name"] == "Updated Restaurant"