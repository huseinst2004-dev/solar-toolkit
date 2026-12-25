"""PV module temperature and power, and monthly energy yield."""

from __future__ import annotations

NOCT_IRRADIANCE = 800.0  # W/m^2 at which the NOCT is defined
NOCT_AMBIENT = 20.0  # deg C at which the NOCT is defined


def cell_temperature(poa: float, ambient: float, noct: float = 45.0) -> float:
    """Cell temperature in deg C from the NOCT rating: ``Tc = Ta + (NOCT - 20) / 800 * G``."""
    if poa < 0:
        raise ValueError("irradiance cannot be negative")
    return ambient + (noct - NOCT_AMBIENT) / NOCT_IRRADIANCE * poa


def dc_power(poa: float, cell_temp: float, p_stc: float, gamma: float = -0.0035) -> float:
    """DC power of an array in the units of ``p_stc`` (PVWatts model).

    ``p_stc`` is the rating at 1000 W/m^2 and 25 deg C. ``gamma`` is the power
    temperature coefficient per kelvin (-0.35 %/K is typical for silicon).
    """
    if p_stc < 0:
        raise ValueError("p_stc cannot be negative")
    return p_stc * (max(poa, 0.0) / 1000.0) * (1.0 + gamma * (cell_temp - 25.0))
