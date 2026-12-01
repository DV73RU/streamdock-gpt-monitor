
import pytest

from src.models import RateLimit


@pytest.mark.parametrize(
    "used, expected",
    [
        (0, 100),
        (1, 99),
        (3, 97),
        (50, 50),
        (99, 1),
        (100, 0),
    ],
)
def test_remaining_percent(used, expected):
    limit = RateLimit(
        used_percent=used,
        window_minutes=300,
        resets_at=None,
    )

    assert limit.remaining_percent == expected


@pytest.mark.parametrize("used", [-1, 101])
def test_invalid_used_percent(used):
    with pytest.raises(ValueError):
        RateLimit(
            used_percent=used,
            window_minutes=300,
            resets_at=None,
        )
