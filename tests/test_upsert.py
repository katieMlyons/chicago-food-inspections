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