
from decimal import Decimal

import pytest

from src.parser import CodexUsageParser
from src.exceptions import CodexParseError


@pytest.fixture
def response():
    return {
        "result": {
            "ordinaryUsageAllowed": True,
            "rateLimits": {
                "primary": {
                    "usedPercent": 1,
                    "windowDurationMins": 300,
                    "resetsAt": 1796117090,
                },
                "secondary": {
                    "usedPercent": 3,
                    "windowDurationMins": 10080,
                    "resetsAt": 1796184271,
                },
                "credits": {
                    "hasCredits": False,
                    "unlimited": False,
                    "balance": "0",
                },
                "planType": "plus",
            },
            "rateLimitResetCredits": {
                "availableCount": 2,
            },
        }
    }


def test_parse_usage(response):
    usage = CodexUsageParser().parse(response)

    assert usage.five_hour.remaining_percent == 99
    assert usage.weekly.remaining_percent == 97
    assert usage.credits.balance == Decimal("0")
    assert usage.reset_credits == 2
    assert usage.plan_type == "plus"
    assert usage.usage_allowed is True


def test_missing_credits(response):
    response["result"]["rateLimits"]["credits"] = None

    usage = CodexUsageParser().parse(response)

    assert usage.credits is None


def test_missing_limit(response):
    response["result"]["rateLimits"]["primary"] = None

    usage = CodexUsageParser().parse(response)

    assert usage.five_hour is None
    assert usage.weekly.remaining_percent == 97


def test_swapped_limits(response):
    limits = response["result"]["rateLimits"]

    limits["primary"], limits["secondary"] = (
        limits["secondary"],
        limits["primary"],
    )

    usage = CodexUsageParser().parse(response)

    assert usage.five_hour.remaining_percent == 99
    assert usage.weekly.remaining_percent == 97


def test_invalid_response():
    with pytest.raises(CodexParseError):
        CodexUsageParser().parse({})
