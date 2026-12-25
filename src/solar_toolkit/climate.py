"""Simple ambient-temperature climatology: monthly mean and daily swing."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Climate:
    """Monthly mean temperature and mean daily range, both in deg C (index 0 = January)."""

    monthly_mean: tuple[float, ...]
    daily_range: tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.monthly_mean) != 12 or len(self.daily_range) != 12:
            raise ValueError("monthly_mean and daily_range need 12 values each")
        if any(r < 0 for r in self.daily_range):
            raise ValueError("daily_range cannot be negative")

    def temperature(self, month: int, solar_hour: float) -> float:
        """Air temperature for a month (1-12) and local solar hour, peaking at 15:00."""
        if not 1 <= month <= 12:
            raise ValueError("month must be 1-12")
        mean = self.monthly_mean[month - 1]
        swing = self.daily_range[month - 1] / 2.0
        return mean + swing * math.cos(2.0 * math.pi * (solar_hour - 15.0) / 24.0)


# Rounded, approximate normals for central Iraq (Baghdad / Najaf region). They are
# meant as a starting point: replace them with measured data for design work.
IRAQ_CENTRAL = Climate(
    monthly_mean=(10.0, 13.0, 17.0, 23.0, 30.0, 34.0, 36.5, 36.0, 32.0, 26.0, 17.0, 11.5),
    daily_range=(12.0, 13.0, 14.0, 15.0, 17.0, 17.0, 17.0, 17.0, 17.0, 16.0, 14.0, 12.0),
)
