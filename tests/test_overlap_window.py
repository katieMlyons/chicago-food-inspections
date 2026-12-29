from datetime import datetime, timedelta

from python.ingestion.overlap_window import get_incremental_start


def test_default_five_minute_overlap():
    checkpoint = "2026-12-29T10:06:10.965Z"

    result = get_incremental_start(checkpoint)

    expected = "2026-12-29T10:01:10.965000+00:00"

    assert result == expected


def test_custom_overlap_duration():
    checkpoint = "2026-12-29T10:06:10.965Z"

    result = get_incremental_start(
        checkpoint,
        overlap_minutes=10
    )

    expected = "2026-12-29T09:56:10.965000+00:00"

    assert result == expected


def test_result_is_timezone_aware():
    checkpoint = "2026-12-29T10:06:10.965Z"

    result = get_incremental_start(checkpoint)

    result_datetime = datetime.fromisoformat(result)

    assert result_datetime.tzinfo is not None
    assert result_datetime.utcoffset() == timedelta(0)