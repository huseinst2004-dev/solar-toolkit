import pytest

from solar_toolkit.yield_model import cell_temperature


def test_noct_definition_conditions_return_the_noct():
    assert cell_temperature(800.0, 20.0, noct=45.0) == pytest.approx(45.0)


def test_dark_cell_is_at_ambient():
    assert cell_temperature(0.0, 33.0) == 33.0


def test_hotter_with_more_sun_and_hotter_air():
    assert cell_temperature(1000.0, 35.0) > cell_temperature(500.0, 35.0)
    assert cell_temperature(600.0, 40.0) > cell_temperature(600.0, 20.0)


def test_summer_noon_in_a_hot_desert_is_far_above_ambient():
    assert 70.0 < cell_temperature(1000.0, 42.0, noct=45.0) < 85.0


def test_negative_irradiance_rejected():
    with pytest.raises(ValueError):
        cell_temperature(-1.0, 20.0)
