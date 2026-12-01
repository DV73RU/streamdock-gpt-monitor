
import json
import shutil
import subprocess
from queue import Empty, Queue
from threading import Thread
from time import monotonic

from src.exceptions import (
    CodexNotFoundError,
    CodexTimeoutError,
    CodexConnectionError,
    CodexResponseError,
)


class CodexClient:
    def __init__(self, timeout: float = 30):
        self.timeout = timeout
        self.executable = self._find_codex()

    @staticmethod
    def _find_codex() -> str:
        executable = (
            shutil.which("codex.exe")
            or shutil.which("codex.cmd")
            or shutil.which("codex")
        )

        if executable is None:
            raise CodexNotFoundError(
                "Codex CLI not found in PATH"
            )

        return executable

    def get_usage(self) -> dict:
        responses = Queue()

        try:
            process = subprocess.Popen(
                [
                    self.executable,
                    "app-server",
                    "--listen",
                    "stdio://",
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                bufsize=1,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except OSError as error:
            raise CodexConnectionError(
                "Failed to start Codex"
            ) from error

        reader = Thread(
            target=self._read_output,
            args=(process, responses),
            daemon=True,
        )
        reader.start()

        try:
            self._send(
                process,
                {
                    "method": "initialize",
                    "id": 1,
                    "params": {
                        "clientInfo": {
                            "name": "streamdock_gpt_monitor",
                            "version": "0.1.0",
                        }
                    },
                },
            )

            self._receive(responses, 1)

            self._send(
                process,
                {"method": "initialized"},
            )

            self._send(
                process,
                {
                    "method": "account/rateLimits/read",
                    "id": 2,
                },
            )

            response = self._receive(responses, 2)

            return response

        finally:
            self._stop(process)
            reader.join(timeout=2)

    @staticmethod
    def _read_output(process, responses):
        try:
            for line in process.stdout:
                try:
                    data = json.loads(line)

                    if isinstance(data, dict):
                        responses.put(data)

                except json.JSONDecodeError:
                    continue
        finally:
            responses.put(None)

    @staticmethod
    def _send(process, data: dict):
        try:
            process.stdin.write(
                json.dumps(data) + "\n"
            )
            process.stdin.flush()
        except (OSError, ValueError) as error:
            raise CodexConnectionError(
                "Failed to send request"
            ) from error

    def _receive(
        self,
        responses: Queue,
        request_id: int,
    ) -> dict:
        deadline = monotonic() + self.timeout

        while True:
            remaining = deadline - monotonic()

            if remaining <= 0:
                raise CodexTimeoutError(
                    "Codex response timeout"
                )

            try:
                response = responses.get(
                    timeout=remaining
                )
            except Empty as error:
                raise CodexTimeoutError(
                    "Codex response timeout"
                ) from error

            if response is None:
                raise CodexConnectionError(
                    "Codex process disconnected"
                )

            if response.get("id") != request_id:
                continue

            if "error" in response:
                raise CodexResponseError(
                    str(response["error"])
                )

            return response

    @staticmethod
    def _stop(process):
        try:
            if process.poll() is None:
                process.terminate()

                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
        finally:
            process.stdin.close()
