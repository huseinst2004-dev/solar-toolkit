import pytest

from solar_toolkit.inverter import InverterSpec, ModuleSpec, vmp_at, voc_at

MODULE = ModuleSpec(p_stc_w=550.0, voc_stc=49.5, vmp_stc=41.5, isc_stc=14.0, imp_stc=13.3)


def test_voltages_are_the_datasheet_values_at_25c():
    assert voc_at(MODULE, 25.0) == pytest.approx(49.5)
    assert vmp_at(MODULE, 25.0) == pytest.approx(41.5)


def test_cold_raises_and_heat_lowers_the_voltage():
    assert voc_at(MODULE, -5.0) == pytest.approx(49.5 * (1 + 0.0028 * 30))
    assert vmp_at(MODULE, 70.0) == pytest.approx(41.5 * (1 - 0.0036 * 45))
    assert voc_at(MODULE, -10.0) > voc_at(MODULE, 25.0) > voc_at(MODULE, 60.0)


def test_module_validation():
    with pytest.raises(ValueError):
        ModuleSpec(550.0, 40.0, 45.0, 14.0, 13.0)  # vmp above voc
    with pytest.raises(ValueError):
        ModuleSpec(0.0, 49.5, 41.5, 14.0, 13.3)


def test_inverter_validation():
    with pytest.raises(ValueError):
        InverterSpec(5.0, 600.0, 200.0, 800.0)  # mppt max above absolute max
    with pytest.raises(ValueError):
        InverterSpec(-1.0, 1000.0, 200.0, 800.0)


INVERTER = InverterSpec(p_ac_kw=10.0, v_dc_max=1000.0, v_mppt_min=200.0, v_mppt_max=850.0, i_dc_max=26.0)


def test_string_limits_for_a_typical_iraqi_winter_and_summer():
    from solar_toolkit.inverter import string_limits

    lim = string_limits(MODULE, INVERTER, min_ambient=-5.0, max_cell=70.0)
    assert lim.max_modules == 18  # Voc(-5 C) = 53.7 V -> 1000 / 53.7 = 18.6
    assert lim.min_modules == 6  # Vmp(70 C) = 34.8 V -> 200 / 34.8 = 5.75
    assert lim.feasible
    assert lim.max_modules * lim.voc_cold <= INVERTER.v_dc_max


def test_colder_site_allows_fewer_modules():
    from solar_toolkit.inverter import string_limits

    mild = string_limits(MODULE, INVERTER, 5.0, 70.0).max_modules
    cold = string_limits(MODULE, INVERTER, -25.0, 70.0).max_modules
    assert cold < mild


def test_narrow_window_can_be_infeasible():
    from solar_toolkit.inverter import string_limits

    narrow = InverterSpec(5.0, 600.0, 450.0, 560.0)
    lim = string_limits(MODULE, narrow, -5.0, 70.0)
    assert not lim.feasible


def test_temperatures_must_be_ordered():
    from solar_toolkit.inverter import string_limits

    with pytest.raises(ValueError):
        string_limits(MODULE, INVERTER, 30.0, 20.0)
