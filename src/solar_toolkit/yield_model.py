"""PV module temperature and power, and monthly energy yield."""

from __future__ import annotations

NOCT_IRRADIANCE = 800.0  # W/m^2 at which the NOCT is defined
NOCT_AMBIENT = 20.0  # deg C at which the NOCT is defined


def cell_temperature(poa: float, ambient: float, noct: float = 45.0) -> float:
    """Cell temperature in deg C from the NOCT rating: ``Tc = Ta + (NOCT - 20) / 800 * G``."""
    if poa < 0:
        raise ValueError("irradiance cannot be negative")
    return ambient + (noct - NOCT_AMBIENT) / NOCT_IRRADIANCE * poa
