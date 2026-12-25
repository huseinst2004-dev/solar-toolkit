"""Panel geometry: surface normal and the angle between the sun and the panel."""

from __future__ import annotations

import math


def _check(tilt: float, azimuth: float) -> None:
    if not 0.0 <= tilt <= 180.0:
        raise ValueError("tilt must be between 0 and 180 degrees")


def panel_normal(tilt: float, azimuth: float) -> tuple[float, float, float]:
    """Unit normal of a panel as (east, north, up).

    ``tilt`` is the angle from horizontal (0 = flat, 90 = vertical) and ``azimuth``
    is the compass direction the panel faces, clockwise from north (180 = south).
    """
    _check(tilt, azimuth)
    t, a = math.radians(tilt), math.radians(azimuth)
    return (math.sin(t) * math.sin(a), math.sin(t) * math.cos(a), math.cos(t))


def sun_vector(zenith: float, azimuth: float) -> tuple[float, float, float]:
    """Unit vector pointing at the sun as (east, north, up)."""
    z, a = math.radians(zenith), math.radians(azimuth)
    return (math.sin(z) * math.sin(a), math.sin(z) * math.cos(a), math.cos(z))


def cos_angle_of_incidence(tilt: float, panel_azimuth: float, sun_zenith: float, sun_azimuth: float) -> float:
    """Cosine of the angle of incidence (can be negative when the sun is behind the panel)."""
    n = panel_normal(tilt, panel_azimuth)
    s = sun_vector(sun_zenith, sun_azimuth)
    return max(-1.0, min(1.0, n[0] * s[0] + n[1] * s[1] + n[2] * s[2]))


def angle_of_incidence(tilt: float, panel_azimuth: float, sun_zenith: float, sun_azimuth: float) -> float:
    """Angle in degrees between the sun's rays and the panel normal."""
    return math.degrees(math.acos(cos_angle_of_incidence(tilt, panel_azimuth, sun_zenith, sun_azimuth)))
