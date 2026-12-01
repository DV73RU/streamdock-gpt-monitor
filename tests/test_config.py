
import pytest

from src.config import PluginConfig


def test_default_config():
    config = PluginConfig()

    assert config.interval == 60
    assert config.max_credits == 1000
    assert config.show_resets is True
    assert config.click_action == "browser"


def test_empty_settings():
    config = PluginConfig.from_dict({})

    assert config == PluginConfig()


def test_custom_settings():
    config = PluginConfig.from_dict({
        "interval": 120,
        "max_credits": 500,
        "green": "#FFFFFF",
        "show_resets": False,
        "click_action": "refresh",
    })

    assert config.interval == 120
    assert config.max_credits == 500
    assert config.green == "#FFFFFF"
    assert config.show_resets is False
    assert config.click_action == "refresh"


@pytest.mark.parametrize(
    "interval", [0, -1, 29, 3601]
)
def test_invalid_interval(interval):
    with pytest.raises(ValueError):
        PluginConfig(interval=interval)


@pytest.mark.parametrize(
    "interval", [30, 60, 120, 300, 3600]
)
def test_valid_interval(interval):
    config = PluginConfig(interval=interval)

    assert config.interval == interval


@pytest.mark.parametrize(
    "credits", [0, -1, 1000001]
)
def test_invalid_credits(credits):
    with pytest.raises(ValueError):
        PluginConfig(max_credits=credits)


@pytest.mark.parametrize(
    "color",
    ["red", "#123", "#ZZZZZZ", ""],
)
def test_invalid_color(color):
    with pytest.raises(ValueError):
        PluginConfig(green=color)


@pytest.mark.parametrize(
    "action", ["browser", "refresh", "none"]
)
def test_valid_click_action(action):
    config = PluginConfig(click_action=action)

    assert config.click_action == action


def test_invalid_click_action():
    with pytest.raises(ValueError):
        PluginConfig(click_action="invalid")


def test_to_dict():
    config = PluginConfig()

    result = config.to_dict()

    assert result["interval"] == 60
    assert result["green"] == "#40DE80"


def test_round_trip():
    original = PluginConfig(
        interval=120,
        max_credits=500,
        show_resets=False,
    )

    restored = PluginConfig.from_dict(
        original.to_dict()
    )

    assert restored == original


def test_unknown_settings():
    config = PluginConfig.from_dict({
        "unknown_parameter": 123
    })

    assert config == PluginConfig()


def test_invalid_show_resets():
    with pytest.raises(ValueError):
        PluginConfig(show_resets="false")
