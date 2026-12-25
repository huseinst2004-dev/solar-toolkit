import math

import pytest

from solar_toolkit.cables import ac_drop


def test_three_phase_resistive_hand_calculation():
    # 20 A over 50 m of 6 mm2 copper at 20 deg C, unity power factor, 400 V
    r = ac_drop(20.0, 50.0, 6.0, 400.0, temperature=20.0)
    expected = math.sqrt(3) * 20.0 * (0.017241 * 50 / 6)
    assert r.voltage_drop_v == pytest.approx(expected, rel=1e-9)
    assert r.drop_percent == pytest.approx(100 * expected / 400, rel=1e-9)
    assert r.power_loss_w == pytest.approx(3 * 20.0**2 * 0.017241 * 50 / 6)


def test_single_phase_uses_the_round_trip():
    r = ac_drop(16.0, 25.0, 4.0, 230.0, phases=1, temperature=20.0)
    assert r.voltage_drop_v == pytest.approx(2 * 16.0 * (0.017241 * 25 / 4), rel=1e-9)
    assert r.power_loss_w == pytest.approx(2 * 16.0**2 * 0.017241 * 25 / 4)


def test_reactance_matters_at_lower_power_factor():
    unity = ac_drop(30.0, 80.0, 10.0, 400.0, power_factor=1.0)
    lagging = ac_drop(30.0, 80.0, 10.0, 400.0, power_factor=0.8)
    # at unity only R counts; at 0.8 the reactive term adds to the (smaller) resistive one
    assert lagging.voltage_drop_v != pytest.approx(unity.voltage_drop_v)


def test_single_phase_drop_exceeds_three_phase_for_the_same_current():
    one = ac_drop(20.0, 40.0, 6.0, 230.0, phases=1)
    three = ac_drop(20.0, 40.0, 6.0, 400.0, phases=3)
    assert one.voltage_drop_v > three.voltage_drop_v


def test_invalid_arguments_rejected():
    with pytest.raises(ValueError):
        ac_drop(10.0, 10.0, 4.0, 400.0, phases=2)
    with pytest.raises(ValueError):
        ac_drop(10.0, 10.0, 4.0, 400.0, power_factor=0.0)
    with pytest.raises(ValueError):
        ac_drop(10.0, 10.0, 4.0, 0.0)
