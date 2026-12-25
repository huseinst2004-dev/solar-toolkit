# Tilt and orientation

How `solar_toolkit` picks the best fixed tilt and azimuth.

## Pipeline

1. **Sun position** (`sun.sun_position`) for a year of instants. Every 10th day is simulated at 30-minute steps and weighted by the days it represents.
2. **Clear-sky irradiance** (`clearsky.clear_sky`). Direct beam from Meinel and Meinel, `DNI = E0 * 0.7 ** (AM ** 0.678)`, with `E0` from Spencer's formula and air mass from Kasten and Young. Diffuse is 10% of the beam.
3. **Plane of array** (`poa.plane_of_array`). Isotropic sky model: beam `DNI * cos(AOI)`, sky diffuse `DHI * (1 + cos tilt) / 2`, ground `GHI * albedo * (1 - cos tilt) / 2`.
4. **Energy** (`tilt.annual_energy`) integrates the plane-of-array irradiance over the sampled hours.
5. **Search** (`tilt.optimal_tilt`, `tilt.optimal_orientation`) scans tilt (and azimuth) for the maximum.

## Results for Iraq (clear sky, albedo 0.2)

| Site | Best tilt facing south | Winter optimum | Summer optimum | Gain vs flat |
|---|---|---|---|---|
| Najaf | 29 deg | 56 deg | 4 deg | +11.6% |
| Baghdad | 30 deg | 57 deg | 5 deg | +12.6% |
| Basra | 28 deg | 55 deg | 2 deg | +10.5% |

The joint search puts the best azimuth at 180 deg (due south) for all three, as expected. These agree with the usual rule of thumb (latitude minus a few degrees) and with PVGIS-style annual optima for the region.

## Limits

- Clear sky only: real sites lose energy to cloud, dust and haze, so absolute kWh/m2 are upper bounds. The *ranking* of orientations is what matters here.
- Isotropic diffuse underestimates the circumsolar and horizon-brightening parts, which slightly favours steeper tilts in reality.
- No shading, soiling or temperature effects yet. Those belong to the yield model stage.

## Validation

- `tests/test_geometry_vs_pvlib.py`: angle of incidence against `pvlib.irradiance.aoi` on 600 cases.
- `tests/test_clearsky_basics.py`: extraterrestrial flux and air mass against pvlib.
- `tests/test_poa.py`: plane-of-array components against pvlib's isotropic model.
- `tests/test_tilt_optimum.py`: optimum tilt in Najaf, season ordering, hemisphere flip and latitude trend.
