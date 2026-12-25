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
