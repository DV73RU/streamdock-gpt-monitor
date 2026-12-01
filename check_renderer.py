
from src.codex_client import CodexClient
from src.parser import CodexUsageParser
from src.renderer import UsageRenderer


def main():
    client = CodexClient()
    parser = CodexUsageParser()
    renderer = UsageRenderer()

    response = client.get_usage()
    usage = parser.parse(response)

    renderer.save(usage, "preview.png")

    print("Image saved: preview.png")

    image = renderer.render(usage)
    image.show()


if __name__ == "__main__":
    main()
