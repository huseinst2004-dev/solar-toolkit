"""Plane-of-array irradiance with the isotropic-sky (Liu and Jordan) transposition model."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .geometry import cos_angle_of_incidence


@dataclass(frozen=True)
class PlaneOfArray:
    """Irradiance components on the panel surface in W/m^2."""

    direct: float
    sky_diffuse: float
    ground_reflected: float

    @property
    def total(self) -> float:
        return self.direct + self.sky_diffuse + self.ground_reflected


def plane_of_array(
    tilt: float,
    panel_azimuth: float,
    sun_zenith: float,
    sun_azimuth: float,
    dni: float,
    dhi: float,
    ghi: float,
    albedo: float = 0.2,
) -> PlaneOfArray:
    """Split the irradiance on a tilted panel into beam, sky-diffuse and ground-reflected parts."""
    if not 0.0 <= albedo <= 1.0:
        raise ValueError("albedo must be between 0 and 1")
    cos_aoi = cos_angle_of_incidence(tilt, panel_azimuth, sun_zenith, sun_azimuth)
    direct = dni * max(0.0, cos_aoi) if sun_zenith < 90.0 else 0.0
    cos_t = math.cos(math.radians(tilt))
    sky = dhi * (1.0 + cos_t) / 2.0
    ground = ghi * albedo * (1.0 - cos_t) / 2.0
    return PlaneOfArray(direct, sky, ground)
