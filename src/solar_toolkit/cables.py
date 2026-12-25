"""Cable resistance, voltage drop and power loss for DC strings and AC feeders."""

from __future__ import annotations

import math
from dataclasses import dataclass

# Resistivity at 20 deg C in ohm * mm^2 / m and temperature coefficient per kelvin.
COPPER = (0.017241, 0.00393)
ALUMINIUM = (0.028264, 0.00403)
_MATERIALS = {"copper": COPPER, "aluminium": ALUMINIUM, "aluminum": ALUMINIUM}


def resistivity(material: str = "copper", temperature: float = 20.0) -> float:
    """Resistivity in ohm * mm^2 / m at a conductor temperature in deg C."""
    try:
        rho20, alpha = _MATERIALS[material.lower()]
    except KeyError:
        raise ValueError(f"unknown material {material!r}; use 'copper' or 'aluminium'") from None
    return rho20 * (1.0 + alpha * (temperature - 20.0))


def conductor_resistance(length_m: float, cross_section_mm2: float, material: str = "copper", temperature: float = 20.0) -> float:
    """Resistance in ohms of one conductor of the given length and section."""
    if length_m < 0 or cross_section_mm2 <= 0:
        raise ValueError("length must be >= 0 and cross section > 0")
    return resistivity(material, temperature) * length_m / cross_section_mm2


@dataclass(frozen=True)
class DropResult:
    """Voltage drop and loss of a cable run."""

    resistance_ohm: float  # of the whole current path (out and back for DC / per-phase for AC)
    voltage_drop_v: float
    drop_percent: float
    power_loss_w: float


def dc_drop(
    current: float,
    length_m: float,
    cross_section_mm2: float,
    voltage: float,
    material: str = "copper",
    temperature: float = 70.0,
) -> DropResult:
    """DC run with ``length_m`` the one-way distance, so the current travels twice that far.

    The default conductor temperature is 70 deg C, typical of a loaded PV cable.
    """
    if current < 0 or voltage <= 0:
        raise ValueError("current must be >= 0 and voltage > 0")
    r = 2.0 * conductor_resistance(length_m, cross_section_mm2, material, temperature)
    dv = current * r
    return DropResult(r, dv, 100.0 * dv / voltage, current * current * r)


def ac_drop(
    current: float,
    length_m: float,
    cross_section_mm2: float,
    voltage: float,
    phases: int = 3,
    power_factor: float = 1.0,
    material: str = "copper",
    temperature: float = 70.0,
    reactance_ohm_per_km: float = 0.08,
) -> DropResult:
    """AC feeder drop. ``voltage`` is line-to-line for three phases, line-to-neutral for one.

    ``dV = k * I * (R cos(phi) + X sin(phi))`` with ``k = sqrt(3)`` (three-phase) or ``2``
    (single-phase). 0.08 ohm/km is a common reactance for multicore low-voltage cable;
    use the manufacturer's value when you have it.
    """
    if phases not in (1, 3):
        raise ValueError("phases must be 1 or 3")
    if not 0.0 < power_factor <= 1.0:
        raise ValueError("power_factor must be in (0, 1]")
    if current < 0 or voltage <= 0:
        raise ValueError("current must be >= 0 and voltage > 0")
    r = conductor_resistance(length_m, cross_section_mm2, material, temperature)
    x = reactance_ohm_per_km * length_m / 1000.0
    sin_phi = math.sqrt(1.0 - power_factor**2)
    k = math.sqrt(3.0) if phases == 3 else 2.0
    dv = k * current * (r * power_factor + x * sin_phi)
    loss = (3.0 if phases == 3 else 2.0) * current * current * r
    return DropResult(r, dv, 100.0 * dv / voltage, loss)


# Nominal conductor sections of IEC 60228, in mm^2.
STANDARD_SECTIONS = (1.5, 2.5, 4.0, 6.0, 10.0, 16.0, 25.0, 35.0, 50.0, 70.0, 95.0, 120.0, 150.0, 185.0, 240.0)


@dataclass(frozen=True)
class Selection:
    cross_section_mm2: float
    drop: DropResult
    limited_by: str  # "voltage drop" or "ampacity"
    ampacity_checked: bool


def select_cross_section(
    current: float,
    length_m: float,
    voltage: float,
    max_drop_percent: float,
    kind: str = "dc",
    ampacity: dict[float, float] | None = None,
    derating: float = 1.0,
    **drop_kwargs,
) -> Selection:
    """Smallest standard section that keeps the voltage drop within the limit.

    The current-carrying capacity depends on the standard, installation method,
    grouping and ambient temperature, so this library does not embed a table.
    Pass ``ampacity`` (section in mm^2 -> amps, from IEC 60364-5-52, IEC 62548 or
    the cable datasheet for *your* installation) to make the choice respect it, and
    ``derating`` for correction factors already known. Without it only the voltage
    drop is checked and ``ampacity_checked`` is False.
    """
    if kind not in ("dc", "ac"):
        raise ValueError("kind must be 'dc' or 'ac'")
    if max_drop_percent <= 0 or not 0.0 < derating <= 1.0:
        raise ValueError("max_drop_percent must be > 0 and derating in (0, 1]")
    drop_fn = dc_drop if kind == "dc" else ac_drop
    first_ok_by_ampacity = None
    for section in STANDARD_SECTIONS:
        if ampacity is not None:
            rated = ampacity.get(section)
            if rated is None or rated * derating < current:
                continue
        if first_ok_by_ampacity is None:
            first_ok_by_ampacity = section
        result = drop_fn(current, length_m, section, voltage, **drop_kwargs)
        if result.drop_percent <= max_drop_percent:
            limited = "ampacity" if section == first_ok_by_ampacity and ampacity is not None else "voltage drop"
            return Selection(section, result, limited, ampacity is not None)
    raise ValueError("no standard section meets the limits; shorten the run, raise the voltage or relax the drop")


def main(argv: list[str] | None = None) -> int:
    """``python -m solar_toolkit.cables --current 10 --length 30 --voltage 600 --max-drop 1``."""
    import argparse

    p = argparse.ArgumentParser(prog="solar_toolkit.cables", description="Smallest standard cable for a drop limit.")
    p.add_argument("--current", type=float, required=True, help="A")
    p.add_argument("--length", type=float, required=True, help="one-way length in m")
    p.add_argument("--voltage", type=float, required=True, help="V (line-to-line for 3-phase AC)")
    p.add_argument("--max-drop", type=float, default=1.0, help="percent (default 1)")
    p.add_argument("--kind", choices=("dc", "ac"), default="dc")
    p.add_argument("--material", default="copper")
    args = p.parse_args(argv)
    sel = select_cross_section(args.current, args.length, args.voltage, args.max_drop, kind=args.kind, material=args.material)
    d = sel.drop
    print(f"section      {sel.cross_section_mm2:g} mm2 ({args.material})")
    print(f"drop         {d.voltage_drop_v:.2f} V = {d.drop_percent:.2f} %")
    print(f"loss         {d.power_loss_w:.1f} W")
    print("ampacity     NOT checked: verify the current rating for your installation (IEC 60364-5-52 / IEC 62548)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
