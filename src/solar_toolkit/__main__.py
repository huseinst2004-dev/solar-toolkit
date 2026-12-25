"""Command line: ``python -m solar_toolkit LAT LON [YYYY-MM-DD] [--utc-offset HOURS]``."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone

from .sun import sun_position, sun_times


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="solar_toolkit", description="Sun position and daylight for a place and date.")
    p.add_argument("latitude", type=float, help="degrees, north positive")
    p.add_argument("longitude", type=float, help="degrees, east positive")
    p.add_argument("date", nargs="?", help="YYYY-MM-DD (default: today, UTC)")
    p.add_argument("--utc-offset", type=float, default=0.0, help="hours added to UTC for display (Iraq: 3)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    day = (
        datetime.strptime(args.date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        if args.date
        else datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    )
    shift = timedelta(hours=args.utc_offset)
    fmt = lambda d: "--:--" if d is None else (d + shift).strftime("%H:%M")  # noqa: E731
    t = sun_times(args.latitude, args.longitude, day)
    print(f"date        {day:%Y-%m-%d}   (UTC{args.utc_offset:+g})")
    print(f"sunrise     {fmt(t.sunrise)}")
    print(f"solar noon  {fmt(t.solar_noon)}")
    print(f"sunset      {fmt(t.sunset)}")
    print(f"day length  {t.day_length_hours:.2f} h")
    noon = sun_position(args.latitude, args.longitude, t.solar_noon)
    print(f"noon sun    elevation {noon.elevation:.1f} deg, declination {noon.declination:.2f} deg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
