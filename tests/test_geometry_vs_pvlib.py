import itertools

import pytest

from solar_toolkit.geometry import angle_of_incidence

irradiance = pytest.importorskip("pvlib").irradiance


@pytest.mark.parametrize(
    "tilt, panel_az",
    list(itertools.product([0, 15, 30, 45, 60, 90], [90, 135, 180, 225, 270])),
)
def test_angle_of_incidence_matches_pvlib(tilt, panel_az):
    for zen, sun_az in itertools.product([10, 35, 60, 80], [60, 120, 180, 240, 300]):
        mine = angle_of_incidence(tilt, panel_az, zen, sun_az)
        ref = float(irradiance.aoi(tilt, panel_az, zen, sun_az))
        assert mine == pytest.approx(ref, abs=1e-3), (tilt, panel_az, zen, sun_az)
