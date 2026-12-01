
import argparse
import threading
import time

from src.core.plugin import Plugin
from src.core.logger import Logger
from src.core.action_factory import ActionFactory
from src.actions.gpt_monitor import GPTMonitorAction


def main():
    Logger.info("GPT Monitor Plugin Start")

    parser = argparse.ArgumentParser(
        description="StreamDock GPT Monitor"
    )

    parser.add_argument(
        "-port", type=int, required=True
    )

    parser.add_argument(
        "-pluginUUID", type=str, required=True
    )

    parser.add_argument(
        "-registerEvent", type=str, required=True
    )

    parser.add_argument(
        "-info", type=str, required=True
    )

    args = parser.parse_args()

    ActionFactory.register_action(
        "gpt_monitor",
        GPTMonitorAction,
    )
    Logger.info("GPTMonitorAction registered manually")

    time.sleep(1)

    plugin = Plugin(
        args.port,
        args.pluginUUID,
        args.registerEvent,
        args.info,
    )

    stop_event = threading.Event()

    def on_close(ws, close_status_code, close_msg):
        plugin.stop()
        stop_event.set()

        Logger.info("GPT Monitor stopped")

    plugin.ws.on_close = on_close

    stop_event.wait()


if __name__ == "__main__":
    main()
