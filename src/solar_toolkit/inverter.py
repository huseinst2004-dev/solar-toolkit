"""String sizing against inverter voltage windows, DC/AC ratio and clipping."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ModuleSpec:
    """Datasheet values of a PV module at STC."""

    p_stc_w: float
    voc_stc: float
    vmp_stc: float
    isc_stc: float
    imp_stc: float
    beta_voc: float = -0.0028  # per kelvin, fraction of Voc
    beta_vmp: float = -0.0036  # per kelvin, fraction of Vmp

    def __post_init__(self) -> None:
        if min(self.p_stc_w, self.voc_stc, self.vmp_stc, self.isc_stc, self.imp_stc) <= 0:
            raise ValueError("module ratings must be positive")
        if self.vmp_stc >= self.voc_stc:
            raise ValueError("vmp must be below voc")


@dataclass(frozen=True)
class InverterSpec:
    """Datasheet values of a string inverter."""

    p_ac_kw: float
    v_dc_max: float  # absolute maximum DC input voltage
    v_mppt_min: float
    v_mppt_max: float
    i_dc_max: float | None = None  # per MPPT input, A

    def __post_init__(self) -> None:
        if self.p_ac_kw <= 0 or self.v_dc_max <= 0 or self.v_mppt_min <= 0:
            raise ValueError("inverter ratings must be positive")
        if not self.v_mppt_min < self.v_mppt_max <= self.v_dc_max:
            raise ValueError("need v_mppt_min < v_mppt_max <= v_dc_max")


def voc_at(module: ModuleSpec, cell_temp: float) -> float:
    """Open-circuit voltage at a cell temperature (linear coefficient)."""
    return module.voc_stc * (1.0 + module.beta_voc * (cell_temp - 25.0))


def vmp_at(module: ModuleSpec, cell_temp: float) -> float:
    """Maximum-power voltage at a cell temperature (linear coefficient)."""
    return module.vmp_stc * (1.0 + module.beta_vmp * (cell_temp - 25.0))


@dataclass(frozen=True)
class StringLimits:
    min_modules: int
    max_modules: int
    voc_cold: float
    vmp_hot: float
    vmp_cold: float

    @property
    def feasible(self) -> bool:
        return self.min_modules <= self.max_modules


def string_limits(module: ModuleSpec, inverter: InverterSpec, min_ambient: float, max_cell: float) -> StringLimits:
    """Smallest and largest number of modules per string.

    - Upper bound: the cold-weather Voc must stay below the inverter's absolute
      maximum, and the cold Vmp inside the MPPT window.
    - Lower bound: the hot Vmp must stay above the MPPT minimum.

    At night the cell is at ambient temperature, so the coldest cell temperature
    is the coldest expected ambient (``min_ambient``). ``max_cell`` is the hottest
    expected cell temperature.
    """
    if max_cell <= min_ambient:
        raise ValueError("max_cell must be above min_ambient")
    voc_cold = voc_at(module, min_ambient)
    vmp_cold = vmp_at(module, min_ambient)
    vmp_hot = vmp_at(module, max_cell)
    n_max = min(math.floor(inverter.v_dc_max / voc_cold), math.floor(inverter.v_mppt_max / vmp_cold))
    n_min = math.ceil(inverter.v_mppt_min / vmp_hot)
    return StringLimits(n_min, n_max, voc_cold, vmp_hot, vmp_cold)


def dc_ac_ratio(p_dc_kw: float, p_ac_kw: float) -> float:
    """Array rating divided by inverter rating."""
    if p_dc_kw <= 0 or p_ac_kw <= 0:
        raise ValueError("powers must be positive")
    return p_dc_kw / p_ac_kw


def inverter_size_for(p_dc_kw: float, ratio: float = 1.2) -> float:
    """AC rating that gives the wanted DC/AC ratio (1.1-1.3 is common practice)."""
    if p_dc_kw <= 0 or ratio <= 0:
        raise ValueError("p_dc_kw and ratio must be positive")
    return p_dc_kw / ratio


@dataclass(frozen=True)
class ClippingResult:
    ratio: float
    dc_kwh: float  # energy after the inverter efficiency, before the AC limit
    clipped_kwh: float
    loss_fraction: float


def clipping_loss(
    samples,
    tilt: float,
    azimuth: float,
    p_dc_kw: float,
    p_ac_kw: float,
    climate,
    albedo: float = 0.2,
    noct: float = 45.0,
    gamma: float = -0.0035,
    inverter_efficiency: float = 0.97,
) -> ClippingResult:
    """Share of the energy lost because the inverter caps its output at ``p_ac_kw``."""
    from .poa import plane_of_array
    from .yield_model import cell_temperature, dc_power

    if not 0.0 < inverter_efficiency <= 1.0:
        raise ValueError("inverter_efficiency must be in (0, 1]")
    ratio = dc_ac_ratio(p_dc_kw, p_ac_kw)
    total = clipped = 0.0
    for s in samples:
        poa = plane_of_array(tilt, azimuth, s.zenith, s.azimuth, s.dni, s.dhi, s.ghi, albedo).total
        tc = cell_temperature(poa, climate.temperature(s.month, s.solar_hour), noct)
        ac = dc_power(poa, tc, p_dc_kw, gamma) * inverter_efficiency
        total += ac * s.hours
        clipped += max(0.0, ac - p_ac_kw) * s.hours
    return ClippingResult(ratio, total, clipped, clipped / total if total > 0 else 0.0)
