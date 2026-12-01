
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from src.models import RateLimit, Credits, CodexUsage
from src.exceptions import CodexParseError




class CodexUsageParser:
    @staticmethod
    def _parse_limit(data: dict | None) -> RateLimit | None:
        if data is None:
            return None

        resets_at = data.get("resetsAt")

        return RateLimit(
            used_percent=float(data["usedPercent"]),
            window_minutes=int(data["windowDurationMins"]),
            resets_at=(
                datetime.fromtimestamp(
                    resets_at, tz=timezone.utc
                )
                if resets_at is not None
                else None
            ),
        )

    @staticmethod
    def _parse_credits(data: dict | None) -> Credits | None:
        if data is None:
            return None

        balance = data.get("balance")

        return Credits(
            balance=(
                Decimal(str(balance))
                if balance is not None
                else None
            ),
            has_credits=data["hasCredits"],
            unlimited=data["unlimited"],
        )

    def parse(self, response: dict) -> CodexUsage:
        try:
            result = response["result"]
            limits = result["rateLimits"]

            primary = self._parse_limit(
                limits.get("primary")
            )

            secondary = self._parse_limit(
                limits.get("secondary")
            )

            windows = {
                limit.window_minutes: limit
                for limit in (primary, secondary)
                if limit is not None
            }

            reset_credits = result.get(
                "rateLimitResetCredits"
            ) or {}

            return CodexUsage(
                five_hour=windows.get(300),
                weekly=windows.get(10080),
                credits=self._parse_credits(
                    limits.get("credits")
                ),
                reset_credits=reset_credits.get(
                    "availableCount"
                ),
                plan_type=limits.get("planType"),
                usage_allowed=result.get(
                    "ordinaryUsageAllowed"
                ),
                updated_at=datetime.now(timezone.utc),
            )

        except (
            KeyError,
            TypeError,
            ValueError,
            AttributeError,
            OverflowError,
            InvalidOperation,
        ) as error:
            raise CodexParseError(
                f"Invalid Codex response: {error}"
            ) from error
