import math

import pytest

from solar_toolkit.clearsky import air_mass, extraterrestrial_irradiance

pvlib = pytest.importorskip("pvlib")


def test_earth_is_closest_to_the_sun_in_early_january():
    assert extraterrestrial_irradiance(3) > extraterrestrial_irradiance(185)


def test_yearly_swing_is_about_seven_percent():
    values = [extraterrestrial_irradiance(d) for d in range(1, 366)]
    assert (max(values) - min(values)) / 1361.0 == pytest.approx(0.067, abs=0.006)


def test_mean_over_the_year_is_the_solar_constant():
    values = [extraterrestrial_irradiance(d) for d in range(1, 366)]
    assert sum(values) / len(values) == pytest.approx(1361.0, abs=1.0)


@pytest.mark.parametrize("doy", [1, 80, 172, 266, 355])
def test_extraterrestrial_matches_pvlib_spencer(doy):
    ref = float(pvlib.irradiance.get_extra_radiation(doy, solar_constant=1361.0, method="spencer"))
    assert extraterrestrial_irradiance(doy) == pytest.approx(ref, rel=1e-6)


def test_air_mass_is_one_at_zenith():
    assert air_mass(0.0) == pytest.approx(1.0, abs=0.001)


def test_air_mass_grows_towards_the_horizon():
    assert air_mass(60.0) == pytest.approx(2.0, abs=0.02)
    assert air_mass(85.0) > air_mass(80.0) > air_mass(60.0)


def test_air_mass_infinite_below_horizon():
    assert math.isinf(air_mass(95.0))


@pytest.mark.parametrize("zen", [0, 20, 45, 60, 75, 85])
def test_air_mass_matches_pvlib_kasten_young(zen):
    ref = float(pvlib.atmosphere.get_relative_airmass(zen, model="kastenyoung1989"))
    assert air_mass(zen) == pytest.approx(ref, rel=1e-6)
