

import logging
import math

from dataclasses import dataclass
from enum import Enum
from threading import Condition, Event, Lock, Thread
from time import monotonic

from src.codex_client import CodexClient
from src.parser import CodexUsageParser
from src.models import CodexUsage
from src.exceptions import CodexError


logger = logging.getLogger(__name__)


class ServiceStatus(Enum):
    LOADING = "LOADING"
    READY = "READY"
    STALE = "STALE"
    ERROR = "ERROR"


@dataclass(frozen=True, slots=True)
class ServiceState:
    status: ServiceStatus
    usage: CodexUsage | None = None
    error: str | None = None


class UsageService:
    def __init__(
        self,
        client: CodexClient,
        parser: CodexUsageParser,
        interval: float = 60,
    ):
        if not math.isfinite(interval) or interval <= 0:
            raise ValueError("Invalid update interval")

        self._client = client
        self._parser = parser
        self._interval = interval

        self._state = ServiceState(
            status=ServiceStatus.LOADING
        )

        self._lock = Lock()
        self._refresh_lock = Lock()
        self._stop_event = Event()

        self._condition = Condition()
        self._refresh_requested = False

        self._thread: Thread | None = None

    @property
    def state(self) -> ServiceState:
        with self._lock:
            return self._state

    @property
    def interval(self) -> float:
        with self._condition:
            return self._interval

    @property
    def is_running(self) -> bool:
        with self._condition:
            return (
                self._thread is not None
                and self._thread.is_alive()
            )

    def set_interval(self, seconds: float):
        if (
            isinstance(seconds, bool)
            or not isinstance(seconds, (int, float))
            or not math.isfinite(seconds)
            or not 30 <= seconds <= 3600
        ):
            raise ValueError("Invalid update interval")

        with self._condition:
            self._interval = seconds
            self._condition.notify_all()

        logger.info(
            "Update interval changed: %s seconds",
            seconds,
        )

    def request_refresh(self):
        with self._condition:
            self._refresh_requested = True
            self._condition.notify_all()

        logger.info("Manual refresh requested")

    def refresh(self) -> ServiceState:
        with self._refresh_lock:
            try:
                response = self._client.get_usage()
                usage = self._parser.parse(response)

                new_state = ServiceState(
                    status=ServiceStatus.READY,
                    usage=usage,
                )

            except CodexError as error:
                previous = self.state.usage

                status = (
                    ServiceStatus.STALE
                    if previous is not None
                    else ServiceStatus.ERROR
                )

                new_state = ServiceState(
                    status=status,
                    usage=previous,
                    error=str(error),
                )

                logger.warning(
                    "Usage update failed: %s", error
                )

            with self._lock:
                self._state = new_state

            return new_state

    def _run(self):
        last_refresh = None

        while True:
            with self._condition:
                while not self._stop_event.is_set():
                    if (
                        last_refresh is None
                        or self._refresh_requested
                    ):
                        break

                    elapsed = monotonic() - last_refresh
                    remaining = self._interval - elapsed

                    if remaining <= 0:
                        break

                    self._condition.wait(
                        timeout=remaining
                    )

                if self._stop_event.is_set():
                    return

                self._refresh_requested = False

            self.refresh()
            last_refresh = monotonic()

    def start(self):
        with self._condition:
            if self.is_running:
                return

            self._stop_event.clear()
            self._refresh_requested = False

            self._thread = Thread(
                target=self._run,
                name="codex-usage-service",
                daemon=True,
            )

            self._thread.start()

    def stop(self, timeout: float = 75) -> bool:
        with self._condition:
            self._stop_event.set()
            self._condition.notify_all()

            thread = self._thread

        if thread is not None:
            thread.join(timeout=timeout)

        return not self.is_running
