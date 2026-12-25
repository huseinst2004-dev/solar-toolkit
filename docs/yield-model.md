# Yield model

How `solar_toolkit` turns plane-of-array irradiance into monthly energy.

## Steps

1. **Representative days** (`tilt.clear_sky_months`). One clear-sky day per month (Klein's recommended days, close to the monthly mean), weighted by the days in the month.
2. **Plane of array** (`poa.plane_of_array`) at every half hour of that day.
3. **Ambient temperature** (`climate.Climate`). Monthly mean and daily range, with a cosine daily cycle that peaks at 15:00 solar time. `IRAQ_CENTRAL` carries rounded approximate normals for the Baghdad-Najaf region; replace them with measured data for real design work.
4. **Cell temperature** (`yield_model.cell_temperature`): `Tc = Ta + (NOCT - 20) / 800 * G`.
5. **DC power** (`yield_model.dc_power`): the PVWatts form `P = Pstc * G / 1000 * (1 + gamma * (Tc - 25))`, with `gamma = -0.35 %/K` by default.
6. **AC energy**: DC energy times one lumped system efficiency (0.88 by default: inverter, wiring, mismatch and soiling).
7. **Performance ratio**: `PR = E_ac / (H_poa * Pstc)`.

## Example: 5 kWp in Najaf, tilt 29 deg facing south

| Month | POA kWh/m2 | Cell temp | AC kWh | PR |
|---|---|---|---|---|
| Jan | 174 | 35.0 | 737 | 0.849 |
| Apr | 226 | 51.9 | 900 | 0.797 |
| Jul | 228 | 64.6 | 866 | 0.758 |
| Dec | 165 | 35.8 | 697 | 0.847 |
| Year | 2 481 | | 9 859 | |

Specific yield 1 972 kWh/kWp (clear sky). The same array is the most productive in spring (March and April) rather than at the summer solstice, because the summer cell temperature is about 30 K higher and the performance ratio falls from 0.85 to 0.76.

## Limits

- Clear sky only. Real sites lose a further 8-15% to cloud and dust, so treat the totals as an upper bound; the monthly shape and the temperature effect are what this model is good for.
- The ambient model is a smooth cosine with no wind. Wind lowers the cell temperature of real modules.
- One lumped loss factor; no clipping, shading or degradation.

## Validation

- `tests/test_dc_power.py`: matches `pvlib.pvsystem.pvwatts_dc` for 20 irradiance and temperature pairs.
- `tests/test_cell_temperature.py`: returns the NOCT at the NOCT conditions.
- `tests/test_monthly_energy.py`: monthly POA energy sums to the annual integral from `tilt.annual_energy`; hot months have lower performance ratio; the yield scales linearly with array size.
