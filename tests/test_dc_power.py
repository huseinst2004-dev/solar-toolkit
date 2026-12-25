import pytest

from solar_toolkit.yield_model import dc_power

pvlib = pytest.importorskip("pvlib")


def test_rated_power_at_stc():
    assert dc_power(1000.0, 25.0, 5000.0) == pytest.approx(5000.0)


def test_power_is_proportional_to_irradiance_at_25c():
    assert dc_power(500.0, 25.0, 4000.0) == pytest.approx(2000.0)


def test_sixty_five_degree_cell_loses_fourteen_percent():
    assert dc_power(1000.0, 65.0, 1000.0) == pytest.approx(860.0)


def test_cold_cells_beat_the_rating():
    assert dc_power(1000.0, 5.0, 1000.0) > 1000.0


def test_no_sun_no_power():
    assert dc_power(0.0, 40.0, 3000.0) == 0.0


@pytest.mark.parametrize("poa", [100.0, 450.0, 800.0, 1000.0, 1100.0])
@pytest.mark.parametrize("tc", [5.0, 25.0, 45.0, 70.0])
def test_matches_pvlib_pvwatts(poa, tc):
    ref = float(pvlib.pvsystem.pvwatts_dc(poa, tc, 3000.0, -0.0035))
    assert dc_power(poa, tc, 3000.0, -0.0035) == pytest.approx(ref, rel=1e-9)


def test_negative_rating_rejected():
    with pytest.raises(ValueError):
        dc_power(1000.0, 25.0, -1.0)
