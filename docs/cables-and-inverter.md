# Cables and inverter

> **Design responsibility.** These functions do the arithmetic. Current-carrying capacity, protection and compliance depend on the standard (IEC 60364, IEC 62548, local code), the installation method and the cable datasheet, so the library does **not** embed an ampacity table. Always check that yourself.

## Cable resistance, drop and loss (`solar_toolkit.cables`)

- `resistivity(material, T)`: copper 0.017241 and aluminium 0.028264 ohm mm2/m at 20 C, with temperature coefficients 0.00393 and 0.00403 per kelvin.
- `dc_drop(I, L, A, V)`: the current travels `2 L`, so `R = 2 rho L / A`, `dV = I R`, `P = I^2 R`.
- `ac_drop(...)`: `dV = k I (R cos(phi) + X sin(phi))` with `k = sqrt(3)` for three phases and `2` for one phase; a default reactance of 0.08 ohm/km.
- `select_cross_section(...)`: the smallest IEC 60228 section that stays under a drop limit and, if you pass an `ampacity` table, under your own current rating. Without a table the result says `ampacity_checked=False`.

The default conductor temperature is 70 C, typical of a loaded PV cable.

```bash
python -m solar_toolkit.cables --current 10 --length 30 --voltage 600 --max-drop 1
# section 2.5 mm2 (copper), drop 4.95 V = 0.83 %, loss 49.5 W, ampacity NOT checked
```

## String sizing (`solar_toolkit.inverter`)

For a module and an inverter window, `string_limits` returns the allowed number of modules per string:

- **Maximum:** the cold-weather `Voc` stays under the inverter's absolute maximum, and the cold `Vmp` stays under the MPPT maximum.
- **Minimum:** the hot `Vmp` stays above the MPPT minimum.

Example with a 550 W module (Voc 49.5 V, Vmp 41.5 V) and a 1000 V / 200-850 V inverter, ambient low of -5 C and cell temperature up to 70 C: **6 to 18 modules** per string.

## DC/AC ratio and clipping

`clipping_loss` runs the same plane-of-array and temperature model as the yield stage and caps the output at the inverter rating. Najaf, 6 kWp, tilt 29 deg facing south, clear sky:

| DC/AC ratio | Energy lost to clipping |
|---|---|
| 1.0 | 0.00 % |
| 1.1 | 0.00 % |
| 1.2 | 0.22 % |
| 1.3 | 1.58 % |
| 1.5 | 7.68 % |

Because hot cells already lose power, a ratio of 1.2 to 1.3 costs very little in this climate. Real skies are cloudier than the model, so real clipping is lower still.

## Validation

- `tests/test_cables_dc.py`: hand-calculated drop for a 30 m, 6 mm2 string, and `pvlib.pvsystem.dc_ohmic_losses` for the loss.
- `tests/test_cables_ac.py`: three-phase and single-phase hand calculations.
- `tests/test_inverter_voltage.py`: the Iraqi string-limit example, cold sites and infeasible windows.
- `tests/test_inverter_sizing.py`: clipping grows monotonically with the ratio and the energy bookkeeping closes.
