"""Time scales used by the solar position algorithms."""

from __future__ import annotations

from datetime import datetime, timezone

J2000_JD = 2451545.0
_J2000 = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


def to_utc(when: datetime) -> datetime:
    """Return ``when`` as an aware UTC datetime. Naive datetimes are rejected."""
    if when.tzinfo is None or when.tzinfo.utcoffset(when) is None:
        raise ValueError("datetime must be timezone-aware")
    return when.astimezone(timezone.utc)


def julian_day(when: datetime) -> float:
    """Julian day number (days since -4712-01-01 12:00 UT), including the fraction."""
    return J2000_JD + (to_utc(when) - _J2000).total_seconds() / 86400.0


def julian_century(when: datetime) -> float:
    """Julian centuries elapsed since J2000.0."""
    return (julian_day(when) - J2000_JD) / 36525.0
