
from unittest.mock import Mock, patch

import pytest

from src.config import PluginConfig
from src.actions.gpt_monitor import GPTMonitorAction
from src.usage_service import ServiceState, ServiceStatus


@pytest.fixture
def plugin():
    return Mock()


@pytest.fixture
def action(plugin):
    with (
        patch(
            "src.actions.gpt_monitor.CodexClient"
        ),
        patch(
            "src.actions.gpt_monitor.UsageService"
        ) as service_class,
    ):
        service = service_class.return_value

        service.state = ServiceState(
            status=ServiceStatus.LOADING
        )

        monitor = GPTMonitorAction(
            action="com.gpt.streamdock.monitor.gpt_monitor",
            context="test-context",
            settings={},
            plugin=plugin,
        )

        yield monitor

        monitor.on_will_disappear()


def test_default_config(action):
    assert action.config == PluginConfig()


def test_service_started(action):
    action.service.start.assert_called_once()


def test_change_interval(action):
    settings = {"interval": 120}

    action.on_did_receive_settings(settings)

    assert action.config.interval == 120

    action.service.set_interval.assert_called_once_with(
        120
    )


def test_change_colors(action):
    settings = {"green": "#FFFFFF"}

    action.on_did_receive_settings(settings)

    assert action.config.green == "#FFFFFF"
    assert action.renderer.GREEN == "#FFFFFF"


def test_change_max_credits(action):
    action.on_did_receive_settings({
        "max_credits": 500
    })

    assert action.renderer.max_credits == 500


def test_hide_resets(action):
    action.on_did_receive_settings({
        "show_resets": False
    })

    assert action.renderer.config.show_resets is False


def test_invalid_settings_preserve_config(action):
    previous = action.config

    action.on_did_receive_settings({
        "interval": -1
    })

    assert action.config == previous

    action.service.set_interval.assert_not_called()


def test_same_settings(action):
    renderer = action.renderer

    action.on_did_receive_settings(
        action.config.to_dict()
    )

    assert action.renderer is renderer

    action.service.set_interval.assert_not_called()


def test_browser_action(action):
    action.open_url = Mock()

    action.on_key_down({})

    action.open_url.assert_called_once_with(
        "https://chatgpt.com/settings/usage"
        "?utm_source=chatgpt.com&tab=overview"
    )


def test_manual_refresh_action(action):
    action.on_did_receive_settings({
        "click_action": "refresh"
    })

    action.on_key_down({})

    action.service.request_refresh.assert_called_once()


def test_no_click_action(action):
    action.open_url = Mock()

    action.on_did_receive_settings({
        "click_action": "none"
    })

    action.on_key_down({})

    action.open_url.assert_not_called()

    action.service.request_refresh.assert_not_called()


def test_settings_force_redraw(action):
    action.set_image = Mock()

    action.on_did_receive_settings({
        "green": "#FFFFFF"
    })

    action.set_image.assert_called_once()


def test_disappear_stops_service(action):
    action.on_will_disappear()

    action.service.stop.assert_called_once_with(
        timeout=0
    )


def test_disappear_clears_timer(action, plugin):
    action.on_will_disappear()

    plugin.timer.clear_interval.assert_called_once_with(
        "gpt_update_test-context"
    )


def test_inactive_action_ignores_settings(action):
    action.on_will_disappear()

    action.on_did_receive_settings({
        "interval": 120
    })

    assert action.config.interval == 60
