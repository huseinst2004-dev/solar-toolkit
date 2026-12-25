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
            samples.append(Sample(doy, pos.zenith, pos.azimuth, cs.dni, cs.dhi, cs.ghi, minutes / 60.0 * weight_days))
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
