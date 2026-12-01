
from src.config import PluginConfig
from src.codex_client import CodexClient
from src.parser import CodexUsageParser
from src.renderer import UsageRenderer


def main():
    config = PluginConfig(
        max_credits=500,
        green="#00DDFF",
        yellow="#FF9900",
        red="#FF0055",
        blue="#AA55FF",
        show_resets=False,
    )

    client = CodexClient()
    parser = CodexUsageParser()

    renderer = UsageRenderer(config=config)

    usage = parser.parse(client.get_usage())

    renderer.save(usage, "preview_custom.png")

    renderer.render(usage).show()


if __name__ == "__main__":
    main()
