
from pathlib import Path

from src.renderer import UsageRenderer
from src.usage_service import ServiceState, ServiceStatus


def main():
    directory = (
        Path(__file__).parent
        / "com.gpt.streamdock.monitor.sdPlugin"
        / "images"
    )

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    state = ServiceState(
        status=ServiceStatus.LOADING
    )

    image = UsageRenderer().render_state(state)

    image.save(directory / "default.png")
    image.save(directory / "action.png")
    image.save(directory / "plugin.png")

    print("Plugin assets generated")


if __name__ == "__main__":
    main()
