from datetime import datetime, timezone

import pytest

from solar_toolkit.sun import declination, equation_of_time


def utc(y, m, d, h=12, mi=0):
    return datetime(y, m, d, h, mi, tzinfo=timezone.utc)


def test_declination_at_june_solstice():
    assert declination(utc(2026, 6, 21)) == pytest.approx(23.44, abs=0.05)


def test_declination_at_december_solstice():
    assert declination(utc(2026, 12, 21)) == pytest.approx(-23.44, abs=0.05)


def test_declination_near_zero_at_equinox():
    # the March 2026 equinox falls on 20 March at about 14:46 UTC
    assert declination(utc(2026, 3, 20, 14, 46)) == pytest.approx(0.0, abs=0.05)


@pytest.mark.parametrize(
    "when, expected",
    [
        (utc(2026, 2, 11), -14.2),  # yearly minimum
        (utc(2026, 11, 3), 16.4),  # yearly maximum
        (utc(2026, 4, 15), 0.0),  # first zero crossing
    ],
)
def test_equation_of_time_known_points(when, expected):
    assert equation_of_time(when) == pytest.approx(expected, abs=0.6)


def test_equation_of_time_stays_in_physical_range():
    for day in range(1, 366, 5):
        d = datetime.fromordinal(datetime(2026, 1, 1).toordinal() + day - 1)
        eot = equation_of_time(d.replace(hour=12, tzinfo=timezone.utc))
        assert -15.0 < eot < 17.0
