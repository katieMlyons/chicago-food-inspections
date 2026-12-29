from datetime import datetime, timedelta


def get_incremental_start(checkpoint, overlap_minutes=5):
    checkpoint_dt = datetime.fromisoformat(
        checkpoint
    )

    incremental_start = checkpoint_dt - timedelta(
        minutes=overlap_minutes
    )

    return incremental_start.isoformat()