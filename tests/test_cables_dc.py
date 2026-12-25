import pytest

from solar_toolkit.cables import dc_drop

pvlib = pytest.importorskip("pvlib")


def test_hand_calculation_for_a_string_cable():
    # 30 m one-way, 6 mm2 copper at 20 deg C, 10 A on a 600 V string
    r = dc_drop(10.0, 30.0, 6.0, 600.0, temperature=20.0)
    assert r.resistance_ohm == pytest.approx(2 * 0.017241 * 30 / 6)
    assert r.voltage_drop_v == pytest.approx(1.7241, rel=1e-4)
    assert r.drop_percent == pytest.approx(0.2874, rel=1e-3)
    assert r.power_loss_w == pytest.approx(17.241, rel=1e-4)


def test_hotter_cable_drops_more():
    cold = dc_drop(10.0, 50.0, 4.0, 400.0, temperature=20.0)
    hot = dc_drop(10.0, 50.0, 4.0, 400.0, temperature=90.0)
    assert hot.voltage_drop_v > cold.voltage_drop_v * 1.25


def test_loss_grows_with_the_square_of_the_current():
    a = dc_drop(5.0, 40.0, 6.0, 500.0)
    b = dc_drop(10.0, 40.0, 6.0, 500.0)
    assert b.power_loss_w == pytest.approx(4 * a.power_loss_w)
    assert b.voltage_drop_v == pytest.approx(2 * a.voltage_drop_v)


def test_doubling_the_section_halves_the_drop():
    a = dc_drop(12.0, 60.0, 4.0, 600.0)
    b = dc_drop(12.0, 60.0, 8.0, 600.0)
    assert b.voltage_drop_v == pytest.approx(a.voltage_drop_v / 2)


@pytest.mark.parametrize("amps", [2.0, 9.0, 18.0])
def test_loss_matches_pvlib_ohmic_losses(amps):
    r = dc_drop(amps, 35.0, 6.0, 700.0)
    assert r.power_loss_w == pytest.approx(float(pvlib.pvsystem.dc_ohmic_losses(r.resistance_ohm, amps)))


def test_invalid_inputs_rejected():
    with pytest.raises(ValueError):
        dc_drop(-1.0, 10.0, 4.0, 400.0)
    with pytest.raises(ValueError):
        dc_drop(5.0, 10.0, 4.0, 0.0)
