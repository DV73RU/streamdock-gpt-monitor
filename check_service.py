
import logging
from time import sleep

from src.codex_client import CodexClient
from src.parser import CodexUsageParser
from src.usage_service import UsageService
from src.renderer import UsageRenderer


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


def main():
    service = UsageService(
        client=CodexClient(),
        parser=CodexUsageParser(),
        interval=10,
    )

    renderer = UsageRenderer()
    last_state = None

    service.start()

    try:
        while True:
            state = service.state

            if state != last_state:
                print(f"Status: {state.status.value}")

                if state.usage is not None:
                    renderer.save(
                        state.usage,
                        "preview.png",
                    )

                    print(
                        "Image updated:",
                        state.usage.updated_at.astimezone()
                    )

                if state.error:
                    print(f"Error: {state.error}")

                last_state = state

            sleep(1)

    except KeyboardInterrupt:
        print("Stopping service...")

    finally:
        if service.stop():
            print("Service stopped")
        else:
            print("Service stop timeout")


if __name__ == "__main__":
    main()
