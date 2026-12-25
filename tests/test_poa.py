import itertools

import pytest

from solar_toolkit.poa import plane_of_array

pvlib = pytest.importorskip("pvlib")


def test_flat_panel_sees_the_horizontal_irradiance():
    p = plane_of_array(0, 180, 30.0, 150.0, dni=800.0, dhi=80.0, ghi=800.0 * 0.866 + 80.0)
    assert p.ground_reflected == 0.0
    assert p.total == pytest.approx(800.0 * 0.8660254 + 80.0, rel=1e-6)


def test_vertical_panel_collects_half_of_the_ground_reflection():
    p = plane_of_array(90, 180, 60.0, 0.0, dni=0.0, dhi=100.0, ghi=500.0, albedo=0.4)
    assert p.sky_diffuse == pytest.approx(50.0)
    assert p.ground_reflected == pytest.approx(500.0 * 0.4 * 0.5)


def test_no_beam_when_the_sun_is_behind_the_panel():
    assert plane_of_array(30, 180, 80.0, 0.0, 700.0, 70.0, 200.0).direct == 0.0


def test_no_beam_at_night():
    assert plane_of_array(30, 180, 100.0, 180.0, 500.0, 50.0, 0.0).direct == 0.0


def test_invalid_albedo_rejected():
    with pytest.raises(ValueError):
        plane_of_array(30, 180, 30.0, 180.0, 1.0, 1.0, 1.0, albedo=1.5)


@pytest.mark.parametrize("tilt, panel_az", list(itertools.product([0, 20, 35, 60, 90], [90, 180, 270])))
def test_matches_pvlib_isotropic_model(tilt, panel_az):
    for zen, sun_az in itertools.product([15, 45, 70], [100, 180, 260]):
        dni, dhi = 750.0, 90.0
        ghi = dni * __import__("math").cos(__import__("math").radians(zen)) + dhi
        mine = plane_of_array(tilt, panel_az, zen, sun_az, dni, dhi, ghi, albedo=0.25)
        ref = pvlib.irradiance.get_total_irradiance(
            tilt, panel_az, zen, sun_az, dni, ghi, dhi, albedo=0.25, model="isotropic"
        )
        assert mine.total == pytest.approx(float(ref["poa_global"]), rel=1e-6), (tilt, panel_az, zen, sun_az)
        assert mine.direct == pytest.approx(float(ref["poa_direct"]), rel=1e-6, abs=1e-9)
