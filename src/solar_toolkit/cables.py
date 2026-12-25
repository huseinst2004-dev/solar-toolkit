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


@dataclass(frozen=True)
class DropResult:
    """Voltage drop and loss of a cable run."""

    resistance_ohm: float  # of the whole current path (out and back for DC / per-phase for AC)
    voltage_drop_v: float
    drop_percent: float
    power_loss_w: float


def dc_drop(
    current: float,
    length_m: float,
    cross_section_mm2: float,
    voltage: float,
    material: str = "copper",
    temperature: float = 70.0,
) -> DropResult:
    """DC run with ``length_m`` the one-way distance, so the current travels twice that far.

    The default conductor temperature is 70 deg C, typical of a loaded PV cable.
    """
    if current < 0 or voltage <= 0:
        raise ValueError("current must be >= 0 and voltage > 0")
    r = 2.0 * conductor_resistance(length_m, cross_section_mm2, material, temperature)
    dv = current * r
    return DropResult(r, dv, 100.0 * dv / voltage, current * current * r)
