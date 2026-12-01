
from datetime import datetime, timezone
from decimal import Decimal
from io import BytesIO
from src.usage_service import ServiceState, ServiceStatus
from src.config import PluginConfig

import pytest
from PIL import Image

from src.models import CodexUsage, Credits, RateLimit
from src.renderer import UsageRenderer


@pytest.fixture
def usage():
    return CodexUsage(
        five_hour=RateLimit(1, 300, None),
        weekly=RateLimit(3, 10080, None),
        credits=Credits(Decimal("0"), False, False),
        reset_credits=2,
        plan_type="plus",
        usage_allowed=True,
        updated_at=datetime.now(timezone.utc),
    )


@pytest.mark.parametrize(
    "percent, expected",
    [
        (100, "#40DE80"),
        (50, "#40DE80"),
        (49, "#FFC342"),
        (20, "#FFC342"),
        (19, "#FF4141"),
        (0, "#FF4141"),
    ],
)
def test_limit_color(percent, expected):
    renderer = UsageRenderer()

    assert renderer._get_limit_color(percent) == expected


def test_render_image(usage):
    image = UsageRenderer().render(usage)

    assert isinstance(image, Image.Image)
    assert image.size == (144, 144)
    assert image.mode == "RGB"


@pytest.mark.parametrize("size", [72, 96, 144, 192])
def test_image_size(usage, size):
    image = UsageRenderer(size=size).render(usage)

    assert image.size == (size, size)


def test_render_png(usage):
    data = UsageRenderer().render_png(usage)

    with Image.open(BytesIO(data)) as image:
        assert image.format == "PNG"
        assert image.size == (144, 144)


def test_save_image(usage, tmp_path):
    path = tmp_path / "preview.png"

    UsageRenderer().save(usage, path)

    assert path.exists()


def test_missing_data():
    usage = CodexUsage(
        five_hour=None,
        weekly=None,
        credits=None,
        reset_credits=None,
        plan_type=None,
        usage_allowed=None,
        updated_at=datetime.now(timezone.utc),
    )

    image = UsageRenderer().render(usage)

    assert image.size == (144, 144)


def test_invalid_max_credits():
    with pytest.raises(ValueError):
        UsageRenderer(max_credits=0)


@pytest.mark.parametrize(
    "status",
    [
        ServiceStatus.LOADING,
        ServiceStatus.ERROR,
    ],
)
def test_render_state_without_data(status):
    state = ServiceState(status=status)

    image = UsageRenderer().render_state(state)

    assert image.size == (144, 144)


@pytest.mark.parametrize(
    "status",
    [
        ServiceStatus.READY,
        ServiceStatus.STALE,
    ],
)
def test_render_state_with_data(status, usage):
    state = ServiceState(
        status=status,
        usage=usage,
    )

    image = UsageRenderer().render_state(state)

    assert image.size == (144, 144)


def test_render_stale_differs_from_ready(usage):
    renderer = UsageRenderer()

    ready = ServiceState(
        status=ServiceStatus.READY,
        usage=usage,
    )

    stale = ServiceState(
        status=ServiceStatus.STALE,
        usage=usage,
    )

    assert (
        renderer.render_state_png(ready)
        != renderer.render_state_png(stale)
    )


def test_stale_preserves_segments(usage):
    renderer = UsageRenderer()

    ready = renderer.render_state(
        ServiceState(ServiceStatus.READY, usage)
    )

    stale = renderer.render_state(
        ServiceState(ServiceStatus.STALE, usage)
    )

    assert (
        ready.crop((0, 25, 144, 144)).tobytes()
        == stale.crop((0, 25, 144, 144)).tobytes()
    )

def test_renderer_default_config():
    renderer = UsageRenderer()

    assert renderer.config == PluginConfig()


def test_renderer_custom_max_credits():
    config = PluginConfig(max_credits=500)
    renderer = UsageRenderer(config=config)

    assert renderer.max_credits == Decimal("500")


def test_renderer_legacy_max_credits():
    renderer = UsageRenderer(max_credits=200)

    assert renderer.max_credits == Decimal("200")


def test_config_has_priority():
    config = PluginConfig(max_credits=500)

    renderer = UsageRenderer(
        max_credits=100,
        config=config,
    )

    assert renderer.max_credits == Decimal("500")


def test_renderer_custom_colors():
    config = PluginConfig(
        green="#00DDFF",
        yellow="#FF9900",
        red="#FF0055",
        blue="#AA55FF",
    )

    renderer = UsageRenderer(config=config)

    assert renderer.GREEN == "#00DDFF"
    assert renderer.YELLOW == "#FF9900"
    assert renderer.RED == "#FF0055"
    assert renderer.BLUE == "#AA55FF"


@pytest.mark.parametrize(
    "percent, expected",
    [
        (80, "#00DDFF"),
        (30, "#FF9900"),
        (10, "#FF0055"),
    ],
)
def test_custom_limit_colors(percent, expected):
    config = PluginConfig(
        green="#00DDFF",
        yellow="#FF9900",
        red="#FF0055",
    )

    renderer = UsageRenderer(config=config)

    assert renderer._get_limit_color(percent) == expected


def test_hide_resets(usage):
    visible = UsageRenderer(
        config=PluginConfig(show_resets=True)
    ).render(usage)

    hidden = UsageRenderer(
        config=PluginConfig(show_resets=False)
    ).render(usage)

    region = (80, 0, 144, 25)

    visible_region = visible.crop(region)
    hidden_region = hidden.crop(region)

    background = (8, 10, 12)

    # При включённой настройке текст присутствует
    assert any(
        pixel != background
        for pixel in visible_region.getdata()
    )

    # При выключенной настройке область пустая
    assert all(
        pixel == background
        for pixel in hidden_region.getdata()
    )

    # Остальная часть изображения не изменилась
    assert (
        visible.crop((0, 25, 144, 144)).tobytes()
        == hidden.crop((0, 25, 144, 144)).tobytes()
    )


def test_custom_segment_color(usage):
    config = PluginConfig(green="#00DDFF")
    renderer = UsageRenderer(config=config)

    image = renderer.render(usage)

    assert image.getpixel((25, 115)) == (0, 221, 255)
