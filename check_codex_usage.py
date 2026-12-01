
import json
import shutil
import subprocess
from queue import Queue
from threading import Thread

codex = (
    shutil.which("codex.exe")
    or shutil.which("codex.cmd")
    or shutil.which("codex")
)

if not codex:
    raise RuntimeError("Codex CLI не найден в PATH")

process = subprocess.Popen(
    [codex, "app-server", "--listen", "stdio://"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True,
    encoding="utf-8",
    bufsize=1,
)

responses = Queue()


def read_output():
    for line in process.stdout:
        try:
            responses.put(json.loads(line))
        except json.JSONDecodeError:
            continue


def send(data):
    process.stdin.write(json.dumps(data) + "\n")
    process.stdin.flush()


def receive(request_id):
    while True:
        response = responses.get(timeout=30)

        if response.get("id") == request_id:
            if "error" in response:
                raise RuntimeError(response["error"])

            return response


Thread(target=read_output, daemon=True).start()

try:
    # Инициализация сервера
    send({
        "method": "initialize",
        "id": 1,
        "params": {
            "clientInfo": {
                "name": "streamdock_gpt_monitor",
                "version": "0.1.0"
            }
        }
    })

    receive(1)

    send({"method": "initialized"})

    # Запрашиваем реальные квоты
    send({
        "method": "account/rateLimits/read",
        "id": 2
    })

    response = receive(2)

    print(json.dumps(
        response,
        indent=4,
        ensure_ascii=False
    ))

finally:
    process.terminate()
    process.wait(timeout=5)
