import pytest

from solar_toolkit.climate import IRAQ_CENTRAL, Climate


def test_warmest_at_three_in_the_afternoon_and_coolest_at_three_in_the_morning():
    temps = {h: IRAQ_CENTRAL.temperature(7, h) for h in range(24)}
    assert max(temps, key=temps.get) == 15
    assert min(temps, key=temps.get) == 3


def test_daily_swing_equals_the_range():
    t = [IRAQ_CENTRAL.temperature(1, h / 4.0) for h in range(96)]
    assert max(t) - min(t) == pytest.approx(IRAQ_CENTRAL.daily_range[0], abs=0.05)


def test_daily_mean_equals_the_monthly_mean():
    for month in range(1, 13):
        t = [IRAQ_CENTRAL.temperature(month, h / 4.0) for h in range(96)]
        assert sum(t) / len(t) == pytest.approx(IRAQ_CENTRAL.monthly_mean[month - 1], abs=1e-6)


def test_summer_is_hotter_than_winter():
    assert IRAQ_CENTRAL.temperature(7, 15) > IRAQ_CENTRAL.temperature(1, 15) + 20.0


def test_wrong_lengths_are_rejected():
    with pytest.raises(ValueError):
        Climate((1.0,) * 11, (1.0,) * 12)


def test_invalid_month_is_rejected():
    with pytest.raises(ValueError):
        IRAQ_CENTRAL.temperature(13, 12.0)
