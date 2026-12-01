
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import Mock
from threading import Event
import pytest

from src.codex_client import CodexClient
from src.parser import CodexUsageParser
from src.models import CodexUsage, Credits, RateLimit
from src.exceptions import CodexConnectionError
from src.usage_service import UsageService, ServiceStatus


@pytest.fixture
def usage():
    return CodexUsage(
        five_hour=RateLimit(1, 300, None),
        weekly=RateLimit(3, 10080, None),
        credits=Credits(Decimal("0"), False, False),
        reset_credits=2,
        plan_type="plus",
        usage_allowed=True,
        updated_at=datetime.now(timezone.utc),
    )


@pytest.fixture
def client():
    return Mock(spec=CodexClient)


@pytest.fixture
def parser(usage):
    parser = Mock(spec=CodexUsageParser)
    parser.parse.return_value = usage

    return parser


@pytest.fixture
def service(client, parser):
    return UsageService(
        client=client,
        parser=parser,
        interval=60,
    )


def test_initial_state(service):
    assert service.state.status == ServiceStatus.LOADING
    assert service.state.usage is None


def test_successful_refresh(service, usage):
    state = service.refresh()

    assert state.status == ServiceStatus.READY
    assert state.usage == usage
    assert state.error is None


def test_client_called(service, client, parser):
    service.refresh()

    client.get_usage.assert_called_once()
    parser.parse.assert_called_once_with(
        client.get_usage.return_value
    )


def test_connection_error(service, client):
    client.get_usage.side_effect = CodexConnectionError(
        "Connection lost"
    )

    state = service.refresh()

    assert state.status == ServiceStatus.ERROR
    assert state.usage is None
    assert state.error == "Connection lost"


def test_cached_data(service, client, usage):
    service.refresh()

    client.get_usage.side_effect = CodexConnectionError(
        "Connection lost"
    )

    state = service.refresh()

    assert state.status == ServiceStatus.STALE
    assert state.usage == usage


def test_recovery_after_error(service, client):
    client.get_usage.side_effect = CodexConnectionError(
        "Connection lost"
    )

    service.refresh()

    client.get_usage.side_effect = None

    state = service.refresh()

    assert state.status == ServiceStatus.READY
    assert state.error is None


def test_start_stop(service):
    service.start()

    try:
        assert service.is_running is True
    finally:
        assert service.stop(timeout=2)

    assert service.is_running is False


def test_invalid_interval(client, parser):
    with pytest.raises(ValueError):
        UsageService(
            client=client,
            parser=parser,
            interval=0,
        )



def test_default_interval(service):
    assert service.interval == 60


def test_change_interval(service):
    service.set_interval(30)

    assert service.interval == 30


@pytest.mark.parametrize(
    "interval", [30, 60, 120, 300, 3600]
)
def test_valid_dynamic_interval(service, interval):
    service.set_interval(interval)

    assert service.interval == interval


@pytest.mark.parametrize(
    "interval",
    [
        0,
        -1,
        29,
        3601,
        float("nan"),
        float("inf"),
        "60",
        None,
        True,
    ],
)
def test_invalid_dynamic_interval(service, interval):
    with pytest.raises(ValueError):
        service.set_interval(interval)

    assert service.interval == 60


def test_change_interval_while_running(service):
    service.start()

    try:
        service.set_interval(120)

        assert service.interval == 120
        assert service.is_running is True

    finally:
        service.stop(timeout=2)


def test_manual_refresh(service, client):
    first_call = Event()
    second_call = Event()

    def get_usage():
        if first_call.is_set():
            second_call.set()
        else:
            first_call.set()

        return {}

    client.get_usage.side_effect = get_usage

    service.start()

    try:
        assert first_call.wait(timeout=2)

        service.request_refresh()

        assert second_call.wait(timeout=2)
        assert client.get_usage.call_count == 2

    finally:
        service.stop(timeout=2)


def test_multiple_refresh_requests(service, client):
    first_call = Event()
    second_call = Event()
    release = Event()

    def get_usage():
        if not first_call.is_set():
            first_call.set()
            release.wait(timeout=5)
        else:
            second_call.set()

        return {}

    client.get_usage.side_effect = get_usage

    service.start()

    try:
        assert first_call.wait(timeout=2)

        for _ in range(10):
            service.request_refresh()

        release.set()

        assert second_call.wait(timeout=2)

    finally:
        release.set()
        assert service.stop(timeout=2)

    assert client.get_usage.call_count == 2


def test_stop_wakes_waiting_thread(service):
    service.set_interval(3600)

    service.start()

    try:
        assert service.stop(timeout=2)
        assert service.is_running is False

    finally:
        service.stop(timeout=2)


def test_change_interval_preserves_cache(service, usage):
    service.refresh()

    service.set_interval(300)

    assert service.state.status == ServiceStatus.READY
    assert service.state.usage == usage


def test_start_is_idempotent(service):
    service.start()

    try:
        original_thread = service._thread

        service.start()

        assert service._thread is original_thread
        assert service.is_running is True

    finally:
        service.stop(timeout=2)

