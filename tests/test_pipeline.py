import json

import pytest

from python.ingestion import pipeline


def setup_pipeline(tmp_path, monkeypatch):
    # use a temp data file
    data_path = tmp_path / "inspections.json"
    pipeline.DATA_PATH = data_path

    existing_records = [
        {
            "inspection_id": "100",
            "dba_name": "Restaurant A",
            ":updated_at": "2026-12-29T10:00:00Z"
        }
    ]

    with data_path.open("w", encoding="utf-8") as file:
        json.dump(existing_records, file)
    
    # Mock the checkpoint
    monkeypatch.setattr(
        pipeline,
        "load_checkpoint",
        lambda: "2026-12-29T10:00:00Z"
    )

    monkeypatch.setattr(
        pipeline,
        "get_incremental_start",
        lambda checkpoint: "2026-12-29T09:55:00+00:00"
    )

    return existing_records, data_path


def test_pipeline_success(tmp_path, monkeypatch):
    existing_records, data_path = setup_pipeline(
        tmp_path, monkeypatch
    )

    incoming_records = [
        {
            "inspection_id": "200",
            "dba_name": "Restaurant B",
            ":updated_at": "2026-12-29T11:00:00Z"
        }
    ]

    monkeypatch.setattr(
        pipeline,
        "fetch_updated_inspections",
        lambda start: incoming_records
    )

    expected_merged = existing_records + incoming_records

    monkeypatch.setattr(
        pipeline,
        "upsert_records",
        lambda existing, incoming: (
            expected_merged, 1, 0, 0
        )
    )

    saved_checkpoints = []

    monkeypatch.setattr(
        pipeline,
        "save_checkpoint",
        lambda timestamp: saved_checkpoints.append(timestamp)
    )

    pipeline.run_pipeline()

    with data_path.open("r", encoding="utf-8") as file:
        saved_records = json.load(file)

    assert len(saved_records) == 2
    assert saved_checkpoints == ["2026-12-29T11:00:00Z"]


def test_pipeline_api_failure(tmp_path, monkeypatch):
    existing_records, data_path = setup_pipeline(
        tmp_path, monkeypatch
    )

    saved_checkpoints = []

    monkeypatch.setattr(
        pipeline,
        "fetch_updated_inspections",
        lambda start: (_ for _ in ()).throw(
            RuntimeError("API unavailable")
        )
    )

    monkeypatch.setattr(
        pipeline,
        "save_checkpoint",
        lambda timestamp: saved_checkpoints.append(timestamp)
    )

    with pytest.raises(RuntimeError, match="API unavailable"):
        pipeline.run_pipeline()

    with data_path.open("r", encoding="utf-8") as file:
        saved_records = json.load(file)

    assert saved_records == existing_records
    assert saved_checkpoints == []


def test_pipeline_save_failure(tmp_path, monkeypatch):
    setup_pipeline(tmp_path, monkeypatch)

    incoming_records = [
        {
            "inspection_id": "200",
            "dba_name": "Restaurant B",
            ":updated_at": "2026-12-29T11:00:00Z"
        }
    ]

    monkeypatch.setattr(
        pipeline,
        "fetch_updated_inspections",
        lambda start: incoming_records
    )

    monkeypatch.setattr(
        pipeline,
        "upsert_records",
        lambda existing, incoming: (
            existing + incoming, 1, 0, 0
        )
    )

    monkeypatch.setattr(
        pipeline,
        "save_data",
        lambda records: (_ for _ in ()).throw(
            OSError("Disk write failed")
        )
    )

    saved_checkpoints = []

    monkeypatch.setattr(
        pipeline,
        "save_checkpoint",
        lambda timestamp: saved_checkpoints.append(timestamp)
    )

    with pytest.raises(OSError, match="Disk write failed"):
        pipeline.run_pipeline()

    assert saved_checkpoints == []