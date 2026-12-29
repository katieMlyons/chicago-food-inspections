from python.ingestion.checkpoint import load_checkpoint, save_checkpoint


def test_load_checkpoint_when_file_does_not_exist(tmp_path):
    checkpoint_path = tmp_path / "checkpoint.json"

    result = load_checkpoint(checkpoint_path)

    assert result == "2026-12-28T00:00:00Z"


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