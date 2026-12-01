
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class RateLimit:
    used_percent: float
    window_minutes: int
    resets_at: datetime | None

    def __post_init__(self):
        if not 0 <= self.used_percent <= 100:
            raise ValueError("Invalid used_percent")

        if self.window_minutes <= 0:
            raise ValueError("Invalid window_minutes")

    @property
    def remaining_percent(self) -> float:
        return 100 - self.used_percent


@dataclass(frozen=True, slots=True)
class Credits:
    balance: Decimal | None
    has_credits: bool
    unlimited: bool


@dataclass(frozen=True, slots=True)
class CodexUsage:
    five_hour: RateLimit | None
    weekly: RateLimit | None
    credits: Credits | None
    reset_credits: int | None
    plan_type: str | None
    usage_allowed: bool | None
    updated_at: datetime
