
import base64

from threading import RLock

from src.core.action import Action
from src.core.logger import Logger

from src.config import PluginConfig
from src.codex_client import CodexClient
from src.parser import CodexUsageParser
from src.renderer import UsageRenderer
from src.usage_service import UsageService

USAGE_URL = (
    "https://chatgpt.com/settings/usage"
    "?utm_source=chatgpt.com&tab=overview"
)

class GPTMonitorAction(Action):

    def __init__(
        self,
        action: str,
        context: str,
        settings: dict,
        plugin,
    ):
        super().__init__(
            action, context, settings, plugin
        )

        self._lock = RLock()
        self._active = True

        self.config = self._load_config(settings)

        self.renderer = UsageRenderer(
            size=144,
            config=self.config,
        )

        self.service = UsageService(
            client=CodexClient(),
            parser=CodexUsageParser(),
            interval=self.config.interval,
        )

        self._last_state = None

        self._timer_id = (
            f"gpt_update_{context}"
        )

        self.service.start()

        self.set_title("")
        self._update_image()

        self.plugin.timer.set_interval(
            self._timer_id,
            1000,
            self._update_image,
        )

        Logger.info(
            f"[GPTMonitor] Initialized: {context}"
        )

        Logger.info(
            f"[GPTMonitor] Config: "
            f"{self.config.to_dict()}"
        )

    @staticmethod
    def _load_config(settings: dict) -> PluginConfig:
        try:
            return PluginConfig.from_dict(
                settings or {}
            )

        except (ValueError, TypeError) as error:
            Logger.error(
                f"[GPTMonitor] Invalid settings: {error}"
            )

            return PluginConfig()

    def _update_image(self):
        with self._lock:
            if not self._active:
                return

            try:
                state = self.service.state

                if state == self._last_state:
                    return

                png = self.renderer.render_state_png(
                    state
                )

                encoded = base64.b64encode(
                    png
                ).decode("ascii")

                image = (
                    f"data:image/png;base64,{encoded}"
                )

                self.set_image(image)
                self._last_state = state

                Logger.info(
                    f"[GPTMonitor] Status: "
                    f"{state.status.value}"
                )

            except Exception as error:
                Logger.error(
                    f"[GPTMonitor] Image error: {error}"
                )

    def on_did_receive_settings(
        self,
        settings: dict,
    ):
        with self._lock:
            if not self._active:
                return

            try:
                new_config = PluginConfig.from_dict(
                    settings
                )

                if new_config == self.config:
                    return

                new_renderer = UsageRenderer(
                    size=144,
                    config=new_config,
                )

                if (
                    new_config.interval
                    != self.config.interval
                ):
                    self.service.set_interval(
                        new_config.interval
                    )

                self.config = new_config
                self.settings = settings
                self.renderer = new_renderer

                self._last_state = None

                self._update_image()

                Logger.info(
                    f"[GPTMonitor] Settings applied: "
                    f"{self.config.to_dict()}"
                )

            except (ValueError, TypeError) as error:
                Logger.error(
                    f"[GPTMonitor] Settings error: "
                    f"{error}"
                )

    def on_key_down(self, payload: dict):
        with self._lock:
            if not self._active:
                return

            action = self.config.click_action

            if action == "browser":
                self.open_url(USAGE_URL)

            elif action == "refresh":
                self.service.request_refresh()

                Logger.info(
                    "[GPTMonitor] Manual refresh"
                )

    def on_key_up(self, payload: dict):
        pass

    def on_will_disappear(self):
        with self._lock:
            self._active = False

        self.plugin.timer.clear_interval(
            self._timer_id
        )

        self.service.stop(timeout=0)

        Logger.info(
            f"[GPTMonitor] Disappeared: {self.context}"
        )
