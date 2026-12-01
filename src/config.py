
import re

from dataclasses import dataclass, asdict


@dataclass(frozen=True, slots=True)
class PluginConfig:
    interval: int = 60
    max_credits: int = 1000

    green: str = "#40DE80"
    yellow: str = "#FFC342"
    red: str = "#FF4141"
    blue: str = "#45A9FF"

    show_resets: bool = True
    click_action: str = "browser"

    def __post_init__(self):
        if not 30 <= self.interval <= 3600:
            raise ValueError("Invalid update interval")

        if not 1 <= self.max_credits <= 1000000:
            raise ValueError("Invalid max_credits")

        for color in (
            self.green,
            self.yellow,
            self.red,
            self.blue,
        ):
            if not isinstance(color, str):
                raise ValueError("Invalid color type")

            if not re.fullmatch(
                r"#[0-9a-fA-F]{6}", color
            ):
                raise ValueError(
                    f"Invalid color: {color}"
                )

        if not isinstance(self.show_resets, bool):
            raise ValueError("Invalid show_resets")

        if self.click_action not in (
            "browser",
            "refresh",
            "none",
        ):
            raise ValueError("Invalid click action")

    @classmethod
    def from_dict(cls, settings: dict):
        defaults = cls()

        return cls(
            interval=int(
                settings.get(
                    "interval", defaults.interval
                )
            ),
            max_credits=int(
                settings.get(
                    "max_credits",
                    defaults.max_credits,
                )
            ),
            green=settings.get(
                "green", defaults.green
            ),
            yellow=settings.get(
                "yellow", defaults.yellow
            ),
            red=settings.get(
                "red", defaults.red
            ),
            blue=settings.get(
                "blue", defaults.blue
            ),
            show_resets=settings.get(
                "show_resets",
                defaults.show_resets,
            ),
            click_action=settings.get(
                "click_action",
                defaults.click_action,
            ),
        )

    def to_dict(self) -> dict:
        return asdict(self)
