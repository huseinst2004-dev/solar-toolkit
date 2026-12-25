# solar-toolkit

Small, dependency-free Python library for the solar calculations a PV designer needs every day. Pure standard library at runtime; `pvlib` is used only in the tests as an independent reference.

## Scope

| Stage | Module | Status |
|---|---|---|
| Time scales (Julian day / century) | `solar_toolkit.timeutils` | planned |
| Sun position, sunrise, sunset (NOAA algorithm) | `solar_toolkit.sun` | planned |
| Panel geometry and angle of incidence | `solar_toolkit.geometry` | planned |
| Optimal tilt and azimuth | `solar_toolkit.tilt` | planned |
| Monthly yield with temperature derating | `solar_toolkit.yield_model` | planned |
| Cable loss and inverter sizing | `solar_toolkit.electrical` | planned |

## Why

Reference sites such as PVGIS are excellent but need internet and a browser. This library does the same geometry offline, with a test suite that compares every result against published values and against `pvlib`.

## Install for development

```bash
pip install -e ".[dev]"
pytest
```

## Conventions

- Latitude is positive north, longitude is positive east, both in degrees.
- Azimuth is measured clockwise from north (0 = N, 90 = E, 180 = S).
- All timestamps must be timezone-aware; they are converted to UTC internally.

## Licence

MIT
