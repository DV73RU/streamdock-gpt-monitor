
from datetime import datetime, timezone
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from src.config import PluginConfig

from PIL import Image, ImageDraw, ImageFont

from src.models import CodexUsage, RateLimit
from src.usage_service import ServiceState, ServiceStatus


class UsageRenderer:
    WIDTH = 144
    HEIGHT = 144
    SEGMENTS = 10

    COLUMN_WIDTH = 36
    COLUMN_POSITIONS = (7, 54, 101)

    BACKGROUND = "#080A0C"
    INACTIVE = "#25292E"
    WHITE = "#FFFFFF"
    GREEN = "#40DE80"
    YELLOW = "#FFC342"
    RED = "#FF4141"
    BLUE = "#45A9FF"
    GRAY = "#AAAAAA"


    def __init__(
        self,
        size: int = 144,
        max_credits: int = 1000,
        config: PluginConfig | None = None,
    ):
        if size <= 0:
            raise ValueError("Invalid image size")

        if config is None:
            config = PluginConfig(
                max_credits=max_credits
            )

        self.config = config
        self.size = size
        self.max_credits = Decimal(config.max_credits)

        self.GREEN = config.green
        self.YELLOW = config.yellow
        self.RED = config.red
        self.BLUE = config.blue

        self.font = self._load_font(18)
        self.small_font = self._load_font(17)
        self.header_font = self._load_font(17)


    @staticmethod
    def _load_font(size: int):
        try:
            return ImageFont.truetype(
                "arialbd.ttf", size
            )
        except OSError:
            return ImageFont.load_default(size=size)

    def _get_limit_color(self, percent: float) -> str:
        if percent >= 50:
            return self.GREEN

        if percent >= 20:
            return self.YELLOW

        return self.RED

    def _fit_font(
        self,
        draw: ImageDraw.ImageDraw,
        value: str,
        max_width: int,
        size: int = 18,
    ):
        font = self._load_font(size)

        while (
            draw.textlength(value, font=font) > max_width
            and size > 7
        ):
            size -= 1
            font = self._load_font(size)

        return font

    def _draw_column(
        self,
        draw: ImageDraw.ImageDraw,
        x: int,
        label: str,
        value: str,
        percent: float | None,
        color: str,
    ):
        active_segments = 0

        if percent is not None:
            percent = max(0, min(100, percent))

            active_segments = int(
                percent / 10 + 0.5
            )

        center_x = x + self.COLUMN_WIDTH / 2

        value_font = self._fit_font(
            draw,
            value,
            max_width=44,
        )

        draw.text(
            (center_x, 33),
            value,
            font=value_font,
            fill=color,
            anchor="mm",
        )

        for index in range(self.SEGMENTS):
            y = 113 - index * 7

            segment_color = (
                color
                if index < active_segments
                else self.INACTIVE
            )

            draw.rounded_rectangle(
                (
                    x,
                    y,
                    x + self.COLUMN_WIDTH - 1,
                    y + 4,
                ),
                radius=1,
                fill=segment_color,
            )

        draw.text(
            (center_x, 131),
            label,
            font=self.small_font,
            fill=self.WHITE,
            anchor="mm",
        )

    def _draw_limit(
        self,
        draw: ImageDraw.ImageDraw,
        x: int,
        label: str,
        limit: RateLimit | None,
    ):
        if limit is None:
            self._draw_column(
                draw, x, label,
                "N/A", None, self.GRAY
            )
            return

        remaining = limit.remaining_percent

        self._draw_column(
            draw=draw,
            x=x,
            label=label,
            value=f"{remaining:g}%",
            percent=remaining,
            color=self._get_limit_color(remaining),
        )

    def _draw_credits(
        self,
        draw: ImageDraw.ImageDraw,
        usage: CodexUsage,
    ):
        credits = usage.credits
        color = self.BLUE

        if credits is None:
            value = "N/A"
            percent = None
            color = self.GRAY

        elif credits.unlimited:
            value = "INF"
            percent = 100

        elif credits.balance is None:
            value = "N/A"
            percent = None
            color = self.GRAY

        else:
            value = f"{credits.balance:g}"

            percent = float(
                credits.balance / self.max_credits * 100
            )

        self._draw_column(
            draw=draw,
            x=self.COLUMN_POSITIONS[2],
            label="CR",
            value=value,
            percent=percent,
            color=color,
        )

    def render(self, usage: CodexUsage) -> Image.Image:
        image = Image.new(
            "RGB",
            (self.WIDTH, self.HEIGHT),
            self.BACKGROUND,
        )

        draw = ImageDraw.Draw(image)



        resets = (
            usage.reset_credits
            if usage.reset_credits is not None
            else "?"
        )

        if self.config.show_resets:
            draw.text(
                (137, 3),
                f"R:{resets}",
                font=self.header_font,
                fill=self.BLUE,
                anchor="ra",
            )



        self._draw_limit(
            draw,
            self.COLUMN_POSITIONS[0],
            "5H",
            usage.five_hour,
        )

        self._draw_limit(
            draw,
            self.COLUMN_POSITIONS[1],
            "7D",
            usage.weekly,
        )

        self._draw_credits(draw, usage)

        if self.size != self.WIDTH:
            image = image.resize(
                (self.size, self.size),
                Image.Resampling.LANCZOS,
            )

        return image

    def render_png(self, usage: CodexUsage) -> bytes:
        image = self.render(usage)

        with BytesIO() as buffer:
            image.save(buffer, format="PNG")
            return buffer.getvalue()

    def save(
        self,
        usage: CodexUsage,
        path: str | Path,
    ):
        self.render(usage).save(path, format="PNG")

    def render_state(
        self,
        state: ServiceState,
    ) -> Image.Image:
        usage = state.usage

        if usage is None:
            usage = CodexUsage(
                five_hour=None,
                weekly=None,
                credits=None,
                reset_credits=None,
                plan_type=None,
                usage_allowed=None,
                updated_at=datetime.now(timezone.utc),
            )

        image = self.render(usage)

        if state.status == ServiceStatus.READY:
            return image

        indicators = {
            ServiceStatus.LOADING: ("...", self.BLUE),
            ServiceStatus.STALE: ("!", self.YELLOW),
            ServiceStatus.ERROR: ("ERR", self.RED),
        }

        text, color = indicators[state.status]

        draw = ImageDraw.Draw(image)
        scale = self.size / self.WIDTH

        draw.rectangle(
            (
                int(80 * scale),
                0,
                self.size - 1,
                int(23 * scale),
            ),
            fill=self.BACKGROUND,
        )

        draw.text(
            (int(137 * scale), int(3 * scale)),
            text,
            font=self._load_font(
                max(1, int(17 * scale))
            ),
            fill=color,
            anchor="ra",
        )

        return image

    def render_state_png(
        self,
        state: ServiceState,
    ) -> bytes:
        image = self.render_state(state)

        with BytesIO() as buffer:
            image.save(buffer, format="PNG")
            return buffer.getvalue()
