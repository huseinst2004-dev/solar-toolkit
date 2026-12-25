"""Annual energy on a tilted plane and the orientation that maximises it."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable

from .clearsky import clear_sky
from .poa import plane_of_array
from .sun import sun_position


@dataclass(frozen=True)
class Sample:
    """One clear-sky instant standing for ``hours`` hours of the year."""

    day_of_year: int
    zenith: float
    azimuth: float
    dni: float
    dhi: float
    ghi: float
    hours: float
    month: int = 0
    solar_hour: float = 12.0  # local apparent solar time, 0-24


def clear_sky_year(
    latitude: float,
    longitude: float,
    year: int = 2026,
    day_step: int = 10,
    minutes: int = 30,
    diffuse_ratio: float = 0.1,
) -> list[Sample]:
    """Sample a whole year of clear-sky irradiance.

    Every ``day_step``-th day is simulated at ``minutes`` resolution and given the
    weight of the days it stands for, which keeps the search fast.
    """
    if day_step < 1 or minutes < 1:
        raise ValueError("day_step and minutes must be positive")
    samples: list[Sample] = []
    days_in_year = 366 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 365
    start = datetime(year, 1, 1, tzinfo=timezone.utc)
    for doy in range(1, days_in_year + 1, day_step):
        weight_days = min(day_step, days_in_year - doy + 1)
        midnight = start + timedelta(days=doy - 1)
        for step in range(0, 1440, minutes):
            when = midnight + timedelta(minutes=step + minutes / 2.0)
            pos = sun_position(latitude, longitude, when)
            if pos.zenith >= 90.0:
                continue
            cs = clear_sky(pos.zenith, doy, diffuse_ratio)
            samples.append(
                Sample(
                    doy, pos.zenith, pos.azimuth, cs.dni, cs.dhi, cs.ghi, minutes / 60.0 * weight_days,
                    month=midnight.month, solar_hour=(12.0 + pos.hour_angle / 15.0) % 24.0,
                )
            )
    return samples


# Klein (1977) representative day of each month: its irradiance is close to the month's mean.
KLEIN_DAYS = (17, 47, 75, 105, 135, 162, 198, 228, 258, 288, 318, 344)


def clear_sky_months(
    latitude: float,
    longitude: float,
    year: int = 2026,
    minutes: int = 30,
    diffuse_ratio: float = 0.1,
) -> list[Sample]:
    """One representative clear-sky day per month, each weighted by the days in that month."""
    if minutes < 1:
        raise ValueError("minutes must be positive")
    import calendar

    samples: list[Sample] = []
    start = datetime(year, 1, 1, tzinfo=timezone.utc)
    for month, doy in enumerate(KLEIN_DAYS, start=1):
        weight_days = calendar.monthrange(year, month)[1]
        if calendar.isleap(year) and doy >= 60:
            doy += 1
        midnight = start + timedelta(days=doy - 1)
        for step in range(0, 1440, minutes):
            when = midnight + timedelta(minutes=step + minutes / 2.0)
            pos = sun_position(latitude, longitude, when)
            if pos.zenith >= 90.0:
                continue
            cs = clear_sky(pos.zenith, doy, diffuse_ratio)
            samples.append(
                Sample(
                    doy, pos.zenith, pos.azimuth, cs.dni, cs.dhi, cs.ghi, minutes / 60.0 * weight_days,
                    month=month, solar_hour=(12.0 + pos.hour_angle / 15.0) % 24.0,
                )
            )
    return samples


Selector = Callable[[Sample], bool]


def annual_energy(
    samples: list[Sample],
    tilt: float,
    azimuth: float,
    albedo: float = 0.2,
    where: Selector | None = None,
) -> float:
    """Energy on the panel plane in kWh/m^2 over the sampled period.

    ``where`` restricts the sum to some samples, for example one season.
    """
    total = 0.0
    for s in samples:
        if where is not None and not where(s):
            continue
        poa = plane_of_array(tilt, azimuth, s.zenith, s.azimuth, s.dni, s.dhi, s.ghi, albedo)
        total += poa.total * s.hours
    return total / 1000.0


def facing_equator(latitude: float) -> float:
    """Compass azimuth that faces the equator: south in the north, north in the south."""
    return 180.0 if latitude >= 0.0 else 0.0


def optimal_tilt(
    samples: list[Sample],
    azimuth: float,
    albedo: float = 0.2,
    where: Selector | None = None,
    step: float = 1.0,
) -> tuple[float, float]:
    """Best tilt (degrees) for a fixed azimuth and the energy it yields (kWh/m^2)."""
    best_tilt, best_energy = 0.0, -1.0
    tilt = 0.0
    while tilt <= 90.0 + 1e-9:
        e = annual_energy(samples, tilt, azimuth, albedo, where)
        if e > best_energy:
            best_tilt, best_energy = tilt, e
        tilt += step
    return best_tilt, best_energy


@dataclass(frozen=True)
class Orientation:
    tilt: float
    azimuth: float
    energy: float  # kWh/m^2 over the sampled period


def optimal_orientation(samples: list[Sample], latitude: float, albedo: float = 0.2) -> Orientation:
    """Search tilt and azimuth together: a coarse grid first, then a fine one around the winner."""
    centre = facing_equator(latitude)
    best = Orientation(0.0, centre, -1.0)
    for az_off in range(-60, 61, 10):
        az = (centre + az_off) % 360.0
        for tilt in range(0, 91, 3):
            e = annual_energy(samples, tilt, az, albedo)
            if e > best.energy:
                best = Orientation(float(tilt), az, e)
    fine = best
    for d_az in range(-10, 11, 2):
        az = (best.azimuth + d_az) % 360.0
        for d_tilt in range(-3, 4):
            tilt = best.tilt + d_tilt
            if not 0.0 <= tilt <= 90.0:
                continue
            e = annual_energy(samples, tilt, az, albedo)
            if e > fine.energy:
                fine = Orientation(tilt, az, e)
    return fine


def main(argv: list[str] | None = None) -> int:
    """``python -m solar_toolkit.tilt LAT LON``: print the best fixed orientation for a site."""
    import argparse

    p = argparse.ArgumentParser(prog="solar_toolkit.tilt", description="Best fixed tilt and azimuth under clear sky.")
    p.add_argument("latitude", type=float)
    p.add_argument("longitude", type=float)
    p.add_argument("--albedo", type=float, default=0.2, help="ground reflectance (default 0.2)")
    args = p.parse_args(argv)
    samples = clear_sky_year(args.latitude, args.longitude)
    best = optimal_orientation(samples, args.latitude, args.albedo)
    face = facing_equator(args.latitude)
    south = optimal_tilt(samples, face, args.albedo)
    winter = optimal_tilt(samples, face, args.albedo, where=lambda s: s.day_of_year <= 60 or s.day_of_year >= 320)[0]
    summer = optimal_tilt(samples, face, args.albedo, where=lambda s: 120 <= s.day_of_year <= 240)[0]
    flat = annual_energy(samples, 0.0, face, args.albedo)
    print(f"best fixed orientation  tilt {best.tilt:.0f} deg, azimuth {best.azimuth:.0f} deg")
    print(f"yearly energy on plane  {best.energy:.0f} kWh/m2 (clear sky), {100 * (best.energy / flat - 1):+.1f}% vs flat")
    print(f"facing the equator      tilt {south[0]:.0f} deg")
    print(f"winter / summer optimum {winter:.0f} deg / {summer:.0f} deg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
