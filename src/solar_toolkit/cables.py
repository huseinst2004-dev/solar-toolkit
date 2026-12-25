"""Cable resistance, voltage drop and power loss for DC strings and AC feeders."""

from __future__ import annotations

import math
from dataclasses import dataclass

# Resistivity at 20 deg C in ohm * mm^2 / m and temperature coefficient per kelvin.
COPPER = (0.017241, 0.00393)
ALUMINIUM = (0.028264, 0.00403)
_MATERIALS = {"copper": COPPER, "aluminium": ALUMINIUM, "aluminum": ALUMINIUM}


def resistivity(material: str = "copper", temperature: float = 20.0) -> float:
    """Resistivity in ohm * mm^2 / m at a conductor temperature in deg C."""
    try:
        rho20, alpha = _MATERIALS[material.lower()]
    except KeyError:
        raise ValueError(f"unknown material {material!r}; use 'copper' or 'aluminium'") from None
    return rho20 * (1.0 + alpha * (temperature - 20.0))


def conductor_resistance(length_m: float, cross_section_mm2: float, material: str = "copper", temperature: float = 20.0) -> float:
    """Resistance in ohms of one conductor of the given length and section."""
    if length_m < 0 or cross_section_mm2 <= 0:
        raise ValueError("length must be >= 0 and cross section > 0")
    return resistivity(material, temperature) * length_m / cross_section_mm2
