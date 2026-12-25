from datetime import datetime, timedelta, timezone

import pytest

from solar_toolkit.timeutils import julian_century, julian_day, to_utc


def test_j2000_epoch():
    assert julian_day(datetime(2000, 1, 1, 12, tzinfo=timezone.utc)) == 2451545.0


def test_known_julian_day_values():
    # Meeus, Astronomical Algorithms, chapter 7
    assert julian_day(datetime(1987, 1, 27, 0, tzinfo=timezone.utc)) == pytest.approx(2446822.5)
    assert julian_day(datetime(1999, 1, 1, 0, tzinfo=timezone.utc)) == pytest.approx(2451179.5)


def test_offset_is_converted_to_utc():
    baghdad = timezone(timedelta(hours=3))
    a = julian_day(datetime(2026, 12, 25, 12, tzinfo=baghdad))
    b = julian_day(datetime(2026, 12, 25, 9, tzinfo=timezone.utc))
    assert a == pytest.approx(b)


def test_julian_century_at_epoch_is_zero():
    assert julian_century(datetime(2000, 1, 1, 12, tzinfo=timezone.utc)) == 0.0


def test_one_century_later():
    assert julian_century(datetime(2100, 1, 1, 12, tzinfo=timezone.utc)) == pytest.approx(1.0, abs=1e-4)


def test_naive_datetime_is_rejected():
    with pytest.raises(ValueError):
        to_utc(datetime(2026, 1, 1))
