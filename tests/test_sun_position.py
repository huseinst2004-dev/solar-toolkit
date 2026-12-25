from datetime import datetime, timezone

import pytest

from solar_toolkit.sun import hour_angle, sun_position

NAJAF = (31.9967, 44.3361)


def utc(y, m, d, h=12, mi=0):
    return datetime(y, m, d, h, mi, tzinfo=timezone.utc)


def test_sun_is_overhead_at_equator_on_equinox_noon():
    pos = sun_position(0.0, 0.0, utc(2026, 3, 20, 12, 0))
    assert pos.elevation > 88.0


def test_solar_noon_elevation_matches_textbook_formula():
    # elevation at solar noon = 90 - |lat - declination|
    pos = sun_position(NAJAF[0], NAJAF[1], utc(2026, 6, 21, 9, 5))
    assert pos.elevation == pytest.approx(90.0 - abs(NAJAF[0] - pos.declination), abs=0.5)


def test_azimuth_is_south_at_noon_in_northern_hemisphere():
    pos = sun_position(NAJAF[0], NAJAF[1], utc(2026, 3, 1, 9, 0))
    assert pos.azimuth == pytest.approx(180.0, abs=8.0)


def test_morning_sun_is_in_the_east_and_afternoon_in_the_west():
    morning = sun_position(NAJAF[0], NAJAF[1], utc(2026, 12, 25, 5, 0))
    afternoon = sun_position(NAJAF[0], NAJAF[1], utc(2026, 12, 25, 12, 0))
    assert 60.0 < morning.azimuth < 140.0
    assert 220.0 < afternoon.azimuth < 300.0


def test_hour_angle_changes_15_degrees_per_hour():
    a = hour_angle(utc(2026, 12, 25, 6), 44.3361)
    b = hour_angle(utc(2026, 12, 25, 7), 44.3361)
    assert b - a == pytest.approx(15.0, abs=0.01)


def test_sun_is_below_horizon_at_night():
    assert sun_position(NAJAF[0], NAJAF[1], utc(2026, 12, 25, 22)).elevation < 0.0


def test_invalid_latitude_is_rejected():
    with pytest.raises(ValueError):
        sun_position(95.0, 0.0, utc(2026, 1, 1))
