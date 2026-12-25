import pytest

from solar_toolkit.tilt import clear_sky_year

NAJAF = (31.9967, 44.3361)


def test_daylight_hours_add_up_to_about_half_the_year():
    s = clear_sky_year(*NAJAF)
    total = sum(x.hours for x in s)
    assert 4300 < total < 4500  # roughly 12 h/day at 32 degrees north


def test_only_daylight_samples_are_kept():
    assert all(x.zenith < 90.0 for x in clear_sky_year(*NAJAF, day_step=30))


def test_equator_has_about_twelve_hours_every_day():
    total = sum(x.hours for x in clear_sky_year(0.0, 20.0))
    assert total == pytest.approx(365 * 12.07, rel=0.02)


def test_annual_horizontal_energy_is_plausible_for_a_desert_site():
    s = clear_sky_year(*NAJAF)
    ghi = sum(x.ghi * x.hours for x in s) / 1000.0
    assert 2000 < ghi < 2900  # kWh/m2/year, clear sky


def test_invalid_resolution_rejected():
    with pytest.raises(ValueError):
        clear_sky_year(*NAJAF, minutes=0)
