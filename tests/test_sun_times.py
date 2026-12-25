from datetime import datetime, timedelta, timezone

import pytest

from solar_toolkit.sun import sun_position, sun_times

NAJAF = (31.9967, 44.3361)
UTC = timezone.utc


def test_najaf_midwinter_day_length():
    t = sun_times(*NAJAF, datetime(2026, 12, 25, tzinfo=UTC))
    assert 10.0 < t.day_length_hours < 10.3


def test_najaf_midsummer_day_length():
    t = sun_times(*NAJAF, datetime(2026, 6, 21, tzinfo=UTC))
    assert 14.0 < t.day_length_hours < 14.4


def test_sunrise_and_sunset_are_symmetric_around_solar_noon():
    t = sun_times(*NAJAF, datetime(2026, 3, 1, tzinfo=UTC))
    assert t.solar_noon - t.sunrise == t.sunset - t.solar_noon


def test_sun_is_on_the_horizon_at_sunrise_and_sunset():
    t = sun_times(*NAJAF, datetime(2026, 9, 10, tzinfo=UTC))
    for moment in (t.sunrise, t.sunset):
        assert sun_position(*NAJAF, moment).elevation == pytest.approx(-0.833, abs=0.15)


def test_sun_is_highest_at_solar_noon():
    t = sun_times(*NAJAF, datetime(2026, 4, 10, tzinfo=UTC))
    noon = sun_position(*NAJAF, t.solar_noon).elevation
    for shift in (-20, 20):
        assert noon >= sun_position(*NAJAF, t.solar_noon + timedelta(minutes=shift)).elevation


def test_local_solar_noon_in_najaf_is_close_to_0900_utc():
    t = sun_times(*NAJAF, datetime(2026, 12, 25, tzinfo=UTC))
    assert 8.9 < t.solar_noon.hour + t.solar_noon.minute / 60 < 9.2


def test_polar_night_and_midnight_sun():
    assert sun_times(80.0, 0.0, datetime(2026, 12, 21, tzinfo=UTC)).sunrise is None
    assert sun_times(80.0, 0.0, datetime(2026, 12, 21, tzinfo=UTC)).day_length_hours == 0.0
    assert sun_times(80.0, 0.0, datetime(2026, 6, 21, tzinfo=UTC)).day_length_hours == 24.0
