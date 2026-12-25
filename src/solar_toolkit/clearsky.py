"""A simple clear-sky irradiance model (extraterrestrial flux, air mass, Meinel direct beam).

This is deliberately light: it is good enough to compare panel orientations
against each other, not to forecast the output of a specific day.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

SOLAR_CONSTANT = 1361.0  # W/m^2, modern TSI value


def extraterrestrial_irradiance(day_of_year: int, solar_constant: float = SOLAR_CONSTANT) -> float:
    """Irradiance on a surface normal to the sun outside the atmosphere (Spencer, 1971)."""
    g = 2.0 * math.pi * (day_of_year - 1) / 365.0
    factor = (
        1.000110
        + 0.034221 * math.cos(g)
        + 0.001280 * math.sin(g)
        + 0.000719 * math.cos(2 * g)
        + 0.000077 * math.sin(2 * g)
    )
    return solar_constant * factor


def air_mass(zenith: float) -> float:
    """Relative optical air mass (Kasten and Young, 1989). Infinite when the sun is below the horizon."""
    if zenith >= 90.0:
        return math.inf
    return 1.0 / (math.cos(math.radians(zenith)) + 0.50572 * (96.07995 - zenith) ** -1.6364)


@dataclass(frozen=True)
class ClearSky:
    """Clear-sky irradiance components in W/m^2."""

    dni: float  # direct beam, normal to the sun
    dhi: float  # diffuse on a horizontal surface
    ghi: float  # global on a horizontal surface


def clear_sky(zenith: float, day_of_year: int, diffuse_ratio: float = 0.1) -> ClearSky:
    """Clear-sky components using Meinel and Meinel's direct-beam relation.

    ``DNI = E0 * 0.7 ** (AM ** 0.678)`` and the diffuse part is taken as a fixed
    fraction of the direct beam (0.1 in the original work).
    """
    if zenith >= 90.0:
        return ClearSky(0.0, 0.0, 0.0)
    e0 = extraterrestrial_irradiance(day_of_year)
    dni = e0 * 0.7 ** (air_mass(zenith) ** 0.678)
    dhi = diffuse_ratio * dni
    ghi = dni * math.cos(math.radians(zenith)) + dhi
    return ClearSky(dni, dhi, ghi)
