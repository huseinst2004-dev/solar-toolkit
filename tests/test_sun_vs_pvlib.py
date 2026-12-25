"""Independent check against pvlib's NREL SPA implementation (skipped if pvlib is absent)."""

from datetime import datetime, timedelta, timezone

import pytest

from solar_toolkit.sun import sun_position

pvlib = pytest.importorskip("pvlib")
pd = pytest.importorskip("pandas")

SITES = {
    "najaf": (31.9967, 44.3361),
    "baghdad": (33.3152, 44.3661),
    "basra": (30.5085, 47.7835),
    "equator": (0.0, 20.0),
    "south": (-33.9, 18.4),
}


def reference(lat, lon, when):
    idx = pd.DatetimeIndex([when])
    # pressure=0 disables the refraction correction, so 'elevation' is purely geometric
    r = pvlib.solarposition.get_solarposition(idx, lat, lon, method="nrel_numpy", pressure=0)
    return float(r["elevation"].iloc[0]), float(r["azimuth"].iloc[0])


def sample_times():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for day in range(0, 360, 30):
        for hour in (3, 6, 9, 12, 15):
            yield start + timedelta(days=day, hours=hour, minutes=7)


@pytest.mark.parametrize("site", sorted(SITES))
def test_matches_pvlib_spa(site):
    lat, lon = SITES[site]
    for when in sample_times():
        ref_el, ref_az = reference(lat, lon, when)
        mine = sun_position(lat, lon, when)
        assert mine.elevation == pytest.approx(ref_el, abs=0.05), (site, when)
        if ref_el > 2.0:  # azimuth is ill-conditioned right at the zenith or horizon
            diff = abs((mine.azimuth - ref_az + 180.0) % 360.0 - 180.0)
            assert diff < 0.2, (site, when, mine.azimuth, ref_az)
