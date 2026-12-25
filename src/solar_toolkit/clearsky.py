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
