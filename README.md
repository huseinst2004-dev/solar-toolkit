# solar-toolkit

[![PyPI](https://img.shields.io/pypi/v/solar-toolkit)](https://pypi.org/project/solar-toolkit/) [![CI](https://github.com/huseinst2004-dev/solar-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/huseinst2004-dev/solar-toolkit/actions/workflows/ci.yml) ![Python](https://img.shields.io/pypi/pyversions/solar-toolkit) ![License](https://img.shields.io/pypi/l/solar-toolkit)

Small, dependency-free Python library for the solar calculations a PV designer needs every day. Pure standard library at runtime; `pvlib` is used only in the tests as an independent reference.

## Install

```bash
pip install solar-toolkit
```

Python 3.9 or newer. No other packages are installed.

## Scope

| Stage | Module | Status |
|---|---|---|
| Time scales (Julian day / century) | `solar_toolkit.timeutils` | done |
| Sun position, sunrise, sunset (NOAA algorithm) | `solar_toolkit.sun` | done, validated against pvlib |
| Panel geometry and angle of incidence | `solar_toolkit.geometry` | done, validated against pvlib |
| Clear-sky irradiance and plane-of-array | `solar_toolkit.clearsky`, `solar_toolkit.poa` | done, validated against pvlib |
| Optimal tilt and azimuth | `solar_toolkit.tilt` | done |
| Monthly yield with temperature derating | `solar_toolkit.yield_model`, `solar_toolkit.climate` | done |
| Cable loss, string sizing, clipping | `solar_toolkit.cables`, `solar_toolkit.inverter` | done |

## Why

Reference sites such as PVGIS are excellent but need internet and a browser. This library does the same geometry offline, with a test suite that compares every result against published values and against `pvlib`.

## Limits (read before relying on it)

- **Clear sky only.** Absolute energy figures are an upper bound: a real site loses a further 8-15 % to cloud, dust and haze. The ranking of orientations, the monthly shape and the temperature effect are what the model is good for.
- **Climate data is approximate.** `IRAQ_CENTRAL` holds rounded normals for the Baghdad-Najaf region. Replace them with measured data for real design work.
- **Electrical safety is not checked.** The cable functions compute voltage drop and loss. They do **not** check whether the cable can carry the current safely; you must verify that against the standards for your installation (IEC 60364-5-52, IEC 62548). Design responsibility stays with you.
- It is a calculation aid, not a substitute for a licensed designer.

## Quick look

Command line (installed with the package):

```bash
solar-toolkit 31.9967 44.3361 2026-12-25 --utc-offset 3   # sun times, Najaf
solar-tilt 31.9967 44.3361                                # best fixed tilt and azimuth
solar-yield 31.9967 44.3361 --kwp 5                       # monthly yield table for 5 kWp
solar-cable --current 10 --length 30 --voltage 600 --max-drop 1
```

Python:

```python
from datetime import datetime, timezone
from solar_toolkit import sun_position, sun_times

pos = sun_position(31.9967, 44.3361, datetime(2026, 12, 25, 9, 0, tzinfo=timezone.utc))
print(round(pos.elevation, 1), round(pos.azimuth, 1))
```

Example output for Najaf: best fixed orientation tilt 29 deg facing south (56 deg for winter, 4 deg for summer), about 11.6 % more energy than a flat panel under clear sky.

Docs: [sun position](https://github.com/huseinst2004-dev/solar-toolkit/blob/main/docs/sun-position.md), [tilt and orientation](https://github.com/huseinst2004-dev/solar-toolkit/blob/main/docs/tilt-and-orientation.md), [yield model](https://github.com/huseinst2004-dev/solar-toolkit/blob/main/docs/yield-model.md), [cables and inverter](https://github.com/huseinst2004-dev/solar-toolkit/blob/main/docs/cables-and-inverter.md).

## Conventions

- Latitude is positive north, longitude is positive east, both in degrees.
- Azimuth is measured clockwise from north (0 = N, 90 = E, 180 = S).
- All timestamps must be timezone-aware; they are converted to UTC internally.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Licence

MIT
