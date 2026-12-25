import pytest

from solar_toolkit.clearsky import clear_sky


def test_night_is_dark():
    c = clear_sky(95.0, 100)
    assert (c.dni, c.dhi, c.ghi) == (0.0, 0.0, 0.0)


def test_overhead_sun_is_near_the_known_clear_sky_value():
    c = clear_sky(0.0, 80)
    assert 900.0 < c.dni < 1000.0  # Meinel gives about 0.7 * 1361
    assert 950.0 < c.ghi < 1100.0


def test_ghi_is_beam_projection_plus_diffuse():
    c = clear_sky(40.0, 172)
    import math

    assert c.ghi == pytest.approx(c.dni * math.cos(math.radians(40.0)) + c.dhi)


def test_irradiance_falls_as_the_sun_gets_lower():
    values = [clear_sky(z, 172).ghi for z in (10, 30, 50, 70, 85)]
    assert values == sorted(values, reverse=True)


def test_diffuse_ratio_is_respected():
    c = clear_sky(30.0, 100, diffuse_ratio=0.2)
    assert c.dhi == pytest.approx(0.2 * c.dni)


def test_closer_to_the_sun_in_january_is_brighter_than_july():
    assert clear_sky(30.0, 3).dni > clear_sky(30.0, 185).dni
