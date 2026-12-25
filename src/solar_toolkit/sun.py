"""Sun position using the NOAA solar calculator equations (Meeus-based).

Accuracy is about 0.01 degree for 1800-2100, which is far better than what PV
design needs. All angles in the public API are degrees.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime

from .timeutils import julian_century


def _rad(x: float) -> float:
    return math.radians(x)


def _geom_mean_longitude(t: float) -> float:
    return (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0


def _geom_mean_anomaly(t: float) -> float:
    return 357.52911 + t * (35999.05029 - 0.0001537 * t)


def _eccentricity(t: float) -> float:
    return 0.016708634 - t * (0.000042037 + 0.0000001267 * t)


def _equation_of_center(t: float) -> float:
    m = _rad(_geom_mean_anomaly(t))
    return (
        math.sin(m) * (1.914602 - t * (0.004817 + 0.000014 * t))
        + math.sin(2 * m) * (0.019993 - 0.000101 * t)
        + math.sin(3 * m) * 0.000289
    )


def _apparent_longitude(t: float) -> float:
    true_long = _geom_mean_longitude(t) + _equation_of_center(t)
    omega = 125.04 - 1934.136 * t
    return true_long - 0.00569 - 0.00478 * math.sin(_rad(omega))


def _obliquity_correction(t: float) -> float:
    seconds = 21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))
    mean = 23.0 + (26.0 + seconds / 60.0) / 60.0
    omega = 125.04 - 1934.136 * t
    return mean + 0.00256 * math.cos(_rad(omega))


def declination(when: datetime) -> float:
    """Solar declination in degrees (positive when the sun is north of the equator)."""
    t = julian_century(when)
    eps = _rad(_obliquity_correction(t))
    lam = _rad(_apparent_longitude(t))
    return math.degrees(math.asin(math.sin(eps) * math.sin(lam)))


def equation_of_time(when: datetime) -> float:
    """Equation of time in minutes (apparent minus mean solar time)."""
    t = julian_century(when)
    eps = _rad(_obliquity_correction(t))
    y = math.tan(eps / 2.0) ** 2
    l0 = _rad(_geom_mean_longitude(t))
    e = _eccentricity(t)
    m = _rad(_geom_mean_anomaly(t))
    eot = (
        y * math.sin(2 * l0)
        - 2 * e * math.sin(m)
        + 4 * e * y * math.sin(m) * math.cos(2 * l0)
        - 0.5 * y * y * math.sin(4 * l0)
        - 1.25 * e * e * math.sin(2 * m)
    )
    return 4.0 * math.degrees(eot)


@dataclass(frozen=True)
class SunPosition:
    """Geometric (no atmospheric refraction) position of the sun."""

    zenith: float
    elevation: float
    azimuth: float
    declination: float
    hour_angle: float
    equation_of_time: float


def hour_angle(when: datetime, longitude: float) -> float:
    """Solar hour angle in degrees, negative before solar noon."""
    from .timeutils import to_utc

    utc = to_utc(when)
    minutes = utc.hour * 60 + utc.minute + utc.second / 60.0 + utc.microsecond / 6e7
    true_solar_time = (minutes + equation_of_time(when) + 4.0 * longitude) % 1440.0
    ha = true_solar_time / 4.0 - 180.0
    return ha + 360.0 if ha < -180.0 else ha


def sun_position(latitude: float, longitude: float, when: datetime) -> SunPosition:
    """Sun zenith, elevation and azimuth (clockwise from north) for a place and instant."""
    if not -90.0 <= latitude <= 90.0:
        raise ValueError("latitude must be between -90 and 90")
    dec = declination(when)
    ha = hour_angle(when, longitude)
    lat_r, dec_r, ha_r = _rad(latitude), _rad(dec), _rad(ha)
    cos_zen = math.sin(lat_r) * math.sin(dec_r) + math.cos(lat_r) * math.cos(dec_r) * math.cos(ha_r)
    cos_zen = max(-1.0, min(1.0, cos_zen))
    zen = math.degrees(math.acos(cos_zen))
    sin_zen = math.sqrt(1.0 - cos_zen * cos_zen)
    if sin_zen < 1e-9 or abs(math.cos(lat_r)) < 1e-9:
        azimuth = 180.0
    else:
        cos_az = (math.sin(lat_r) * cos_zen - math.sin(dec_r)) / (math.cos(lat_r) * sin_zen)
        az = math.degrees(math.acos(max(-1.0, min(1.0, cos_az))))
        azimuth = (az + 180.0) % 360.0 if ha > 0 else (540.0 - az) % 360.0
    return SunPosition(zen, 90.0 - zen, azimuth, dec, ha, equation_of_time(when))


@dataclass(frozen=True)
class SunTimes:
    """Solar noon, sunrise and sunset as aware UTC datetimes (None in polar day/night)."""

    solar_noon: datetime
    sunrise: datetime | None
    sunset: datetime | None
    day_length_hours: float


# Standard horizon: 0.833 deg accounts for refraction and the sun's apparent radius.
SUNRISE_ZENITH = 90.833


def sun_times(latitude: float, longitude: float, day: datetime) -> SunTimes:
    """Sunrise, sunset and solar noon for the UTC date of ``day``."""
    from datetime import timedelta, timezone

    from .timeutils import to_utc

    utc = to_utc(day)
    midnight = utc.replace(hour=0, minute=0, second=0, microsecond=0)
    # evaluate the equation of time and declination near local solar noon
    guess = midnight + timedelta(minutes=720.0 - 4.0 * longitude)
    eot = equation_of_time(guess)
    noon_min = 720.0 - 4.0 * longitude - eot
    noon = midnight + timedelta(minutes=noon_min)
    dec = _rad(declination(noon))
    lat = _rad(latitude)
    cos_ha = math.cos(_rad(SUNRISE_ZENITH)) / (math.cos(lat) * math.cos(dec)) - math.tan(lat) * math.tan(dec)
    if cos_ha > 1.0:  # polar night
        return SunTimes(noon, None, None, 0.0)
    if cos_ha < -1.0:  # midnight sun
        return SunTimes(noon, None, None, 24.0)
    ha = math.degrees(math.acos(cos_ha))
    rise = noon - timedelta(minutes=4.0 * ha)
    sset = noon + timedelta(minutes=4.0 * ha)
    return SunTimes(noon, rise, sset, 8.0 * ha / 60.0)
