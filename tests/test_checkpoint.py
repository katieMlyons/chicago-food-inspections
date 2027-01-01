import pytest

from python.ingestion.checkpoint import (
    initialize_checkpoint,
    load_checkpoint,
    save_checkpoint,
)
from python.ingestion.checkpoint import save_checkpoint as write_checkpoint


def test_initialize_checkpoint_with_latest_timestamp(tmp_path, monkeypatch):
    records = [
        {":updated_at": "2026-12-29T10:06:10.965Z"},
        {":updated_at": "2026-12-30T12:00:00.000Z"},
        {":updated_at": "2026-12-28T08:30:45.123Z"}
    ]

    latest_timestamp = "2026-12-30T12:00:00Z"
    checkpoint_path = tmp_path / "checkpoint.json"

    monkeypatch.setattr(
        "python.ingestion.checkpoint.save_checkpoint",
        lambda timestamp: write_checkpoint(timestamp, checkpoint_path)
    )

    result = initialize_checkpoint(records)

    assert result == latest_timestamp

    saved_timestamp = load_checkpoint(checkpoint_path)
    assert saved_timestamp == latest_timestamp

def test_load_checkpoint_when_file_does_not_exist(tmp_path):
    checkpoint_path = tmp_path / "checkpoint.json"

    with pytest.raises(FileNotFoundError, match="Checkpoint file not found"):
        load_checkpoint(checkpoint_path)


def test_save_and_load_checkpoint(tmp_path):
    checkpoint_path = tmp_path / "checkpoint.json"
    timestamp = "2026-12-29T10:06:10.965Z"

    save_checkpoint(timestamp, checkpoint_path)

    result = load_checkpoint(checkpoint_path)

    assert result == timestamp


def test_checkpoint_file_contains_expected_json(tmp_path):
    checkpoint_path = tmp_path / "checkpoint.json"
    timestamp = "2026-12-29T10:06:10.965Z"

    save_checkpoint(timestamp, checkpoint_path)

    import json

    with checkpoint_path.open("r", encoding="utf-8") as file:
        result = json.load(file)

    assert result == {"last_updated": timestamp}


def test_initialize_checkpoint_rejects_empty_records():
    with pytest.raises(
        ValueError,
        match="Cannot initialize checkpoint with no records"
    ):
        initialize_checkpoint([])


def test_initialize_checkpoint_rejects_missing_timestamp():
    records = [
        {":updated_at": "2026-12-29T10:00:00Z"},
        {"inspection_id": "200"}
    ]

    with pytest.raises(
        ValueError,
        match="missing :updated_at"
    ):
        initialize_checkpoint(records)


def test_initialize_checkpoint_rejects_invalid_timestamp():
    records = [
        {":updated_at": "2026-12-29T10:00:00Z"},
        {":updated_at": "not-a-valid-timestamp"}
    ]

    with pytest.raises(
        ValueError,
        match="invalid :updated_at"
    ):
        initialize_checkpoint(records)


def test_initialize_checkpoint_does_not_overwrite_existing_checkpoint(
    tmp_path, monkeypatch
):
    checkpoint_path = tmp_path / "checkpoint.json"
    original_timestamp = "2026-12-28T10:00:00Z"

    save_checkpoint(original_timestamp, checkpoint_path)

    records = [
        {":updated_at": "2026-12-29T10:00:00Z"},
        {":updated_at": "invalid-timestamp"}
    ]

    monkeypatch.setattr(
        "python.ingestion.checkpoint.save_checkpoint",
        lambda timestamp: save_checkpoint(timestamp, checkpoint_path)
    )

    with pytest.raises(ValueError):
        initialize_checkpoint(records)

    assert load_checkpoint(checkpoint_path) == original_timestamp


def test_initialize_checkpoint_compares_timestamps_in_utc(
    tmp_path, monkeypatch
):
    checkpoint_path = tmp_path / "checkpoint.json"

    monkeypatch.setattr(
        "python.ingestion.checkpoint.save_checkpoint",
        lambda timestamp: write_checkpoint(timestamp, checkpoint_path)
    )

    records = [
        {":updated_at": "2026-12-30T12:00:00+02:00"},
        {":updated_at": "2026-12-30T10:30:00Z"}
    ]

    result = initialize_checkpoint(records)

    assert result == "2026-12-30T10:30:00Z"
    assert load_checkpoint(checkpoint_path) == result