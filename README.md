# solar-toolkit

Small, dependency-free Python library for the solar calculations a PV designer needs every day. Pure standard library at runtime; `pvlib` is used only in the tests as an independent reference.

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

## Install for development

```bash
pip install -e ".[dev]"
pytest
```

## Quick look

```bash
python -m solar_toolkit 31.9967 44.3361 2026-12-25 --utc-offset 3   # Najaf
```

```python
from datetime import datetime, timezone
from solar_toolkit import sun_position, sun_times

pos = sun_position(31.9967, 44.3361, datetime(2026, 12, 25, 9, 0, tzinfo=timezone.utc))
print(round(pos.elevation, 1), round(pos.azimuth, 1))
```

```bash
python -m solar_toolkit.tilt 31.9967 44.3361      # best fixed tilt and azimuth for Najaf
python -m solar_toolkit.yield_model 31.9967 44.3361 --kwp 5   # monthly yield table for 5 kWp
python -m solar_toolkit.cables --current 10 --length 30 --voltage 600 --max-drop 1
```

Docs: [sun position](docs/sun-position.md), [tilt and orientation](docs/tilt-and-orientation.md), [yield model](docs/yield-model.md), [cables and inverter](docs/cables-and-inverter.md).

## Conventions

- Latitude is positive north, longitude is positive east, both in degrees.
- Azimuth is measured clockwise from north (0 = N, 90 = E, 180 = S).
- All timestamps must be timezone-aware; they are converted to UTC internally.

## Licence

MIT
