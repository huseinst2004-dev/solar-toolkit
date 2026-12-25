"""PV module temperature and power, and monthly energy yield."""

from __future__ import annotations

from dataclasses import dataclass

from .climate import Climate
from .poa import plane_of_array
from .tilt import Sample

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


@dataclass(frozen=True)
class MonthResult:
    month: int
    poa_kwh_m2: float  # plane-of-array energy
    mean_cell_temp: float  # irradiance-weighted, deg C
    dc_kwh: float
    ac_kwh: float
    performance_ratio: float


def monthly_energy(
    samples: list[Sample],
    tilt: float,
    azimuth: float,
    p_stc_kw: float,
    climate: Climate,
    albedo: float = 0.2,
    noct: float = 45.0,
    gamma: float = -0.0035,
    system_efficiency: float = 0.88,
) -> list[MonthResult]:
    """Monthly energy of a fixed array.

    ``system_efficiency`` lumps inverter, wiring, mismatch and soiling losses
    (0.88 is a reasonable round number for a dusty site).
    """
    if not 0.0 < system_efficiency <= 1.0:
        raise ValueError("system_efficiency must be in (0, 1]")
    poa_wh = [0.0] * 12
    temp_wh = [0.0] * 12
    dc_wh = [0.0] * 12
    for s in samples:
        if not 1 <= s.month <= 12:
            raise ValueError("samples need a month; build them with clear_sky_months or clear_sky_year")
        p = plane_of_array(tilt, azimuth, s.zenith, s.azimuth, s.dni, s.dhi, s.ghi, albedo).total
        tc = cell_temperature(p, climate.temperature(s.month, s.solar_hour), noct)
        i = s.month - 1
        poa_wh[i] += p * s.hours
        temp_wh[i] += tc * p * s.hours
        dc_wh[i] += dc_power(p, tc, p_stc_kw * 1000.0, gamma) * s.hours
    out = []
    for i in range(12):
        poa_kwh = poa_wh[i] / 1000.0
        dc_kwh = dc_wh[i] / 1000.0
        ac_kwh = dc_kwh * system_efficiency
        mean_tc = temp_wh[i] / poa_wh[i] if poa_wh[i] > 0 else 0.0
        pr = ac_kwh / (poa_kwh * p_stc_kw) if poa_kwh > 0 and p_stc_kw > 0 else 0.0
        out.append(MonthResult(i + 1, poa_kwh, mean_tc, dc_kwh, ac_kwh, pr))
    return out


MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def main(argv: list[str] | None = None) -> int:
    """``python -m solar_toolkit.yield_model LAT LON --kwp 5``: monthly yield table (clear sky)."""
    import argparse

    from .climate import IRAQ_CENTRAL
    from .tilt import clear_sky_months, facing_equator, optimal_orientation

    p = argparse.ArgumentParser(prog="solar_toolkit.yield_model", description="Monthly yield of a fixed PV array, clear sky.")
    p.add_argument("latitude", type=float)
    p.add_argument("longitude", type=float)
    p.add_argument("--kwp", type=float, default=5.0, help="array rating at STC in kW")
    p.add_argument("--tilt", type=float, help="panel tilt (default: the optimum for the site)")
    p.add_argument("--azimuth", type=float, help="panel azimuth (default: facing the equator)")
    p.add_argument("--efficiency", type=float, default=0.88, help="inverter, wiring and soiling losses combined")
    args = p.parse_args(argv)
    samples = clear_sky_months(args.latitude, args.longitude)
    if args.tilt is None:
        args.tilt = optimal_orientation(samples, args.latitude).tilt
    if args.azimuth is None:
        args.azimuth = facing_equator(args.latitude)
    rows = monthly_energy(samples, args.tilt, args.azimuth, args.kwp, IRAQ_CENTRAL, system_efficiency=args.efficiency)
    print(f"array {args.kwp:g} kWp, tilt {args.tilt:.0f} deg, azimuth {args.azimuth:.0f} deg (clear sky, central-Iraq temperatures)")
    print("month  POA kWh/m2  Tcell C  AC kWh    PR")
    for name, r in zip(MONTHS, rows):
        print(f"{name:5} {r.poa_kwh_m2:10.0f} {r.mean_cell_temp:8.1f} {r.ac_kwh:7.0f} {r.performance_ratio:6.3f}")
    total = sum(r.ac_kwh for r in rows)
    print(f"year  {sum(r.poa_kwh_m2 for r in rows):10.0f} {'':8} {total:7.0f}   specific yield {total / args.kwp:.0f} kWh/kWp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
