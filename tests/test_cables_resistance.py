import pytest

from solar_toolkit.cables import conductor_resistance, resistivity


def test_copper_resistivity_at_20c():
    assert resistivity("copper", 20.0) == pytest.approx(0.017241)


def test_resistivity_rises_with_temperature():
    assert resistivity("copper", 70.0) == pytest.approx(0.017241 * (1 + 0.00393 * 50))
    assert resistivity("copper", 90.0) > resistivity("copper", 20.0) * 1.27


def test_aluminium_is_about_sixty_percent_more_resistive_than_copper():
    assert resistivity("aluminium") / resistivity("copper") == pytest.approx(1.64, abs=0.01)


def test_resistance_scales_with_length_and_inversely_with_section():
    base = conductor_resistance(100.0, 10.0)
    assert conductor_resistance(200.0, 10.0) == pytest.approx(2 * base)
    assert conductor_resistance(100.0, 20.0) == pytest.approx(base / 2)


def test_textbook_value_for_100_m_of_10_mm2_copper():
    assert conductor_resistance(100.0, 10.0) == pytest.approx(0.17241)


def test_unknown_material_and_bad_inputs_rejected():
    with pytest.raises(ValueError):
        resistivity("gold")
    with pytest.raises(ValueError):
        conductor_resistance(10.0, 0.0)
    with pytest.raises(ValueError):
        conductor_resistance(-1.0, 4.0)
