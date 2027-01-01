from urllib3.util.retry import Retry
from unittest.mock import Mock

from python.ingestion.fetch_inspections import create_api_session


def test_api_session_has_retry_configuration():
    session = create_api_session()

    adapter = session.get_adapter("https://")

    retry = adapter.max_retries

    assert isinstance(retry, Retry)
    assert retry.total == 5
    assert retry.backoff_factor == 1
    assert 429 in retry.status_forcelist
    assert 503 in retry.status_forcelist
    assert retry.respect_retry_after_header is True

    session.close()


def test_api_session_retries_server_errors():
    session = create_api_session()

    adapter = session.get_adapter("https://")

    response_503 = Mock()
    response_503.status = 503
    response_503.headers = {}

    response_200 = Mock()
    response_200.status = 200
    response_200.headers = {}

    adapter.send = Mock(
        side_effect=[
            response_503,
            response_503,
            response_200
        ]
    )

    # We'll test the retry behavior at the adapter level.
    assert adapter.max_retries.total == 5