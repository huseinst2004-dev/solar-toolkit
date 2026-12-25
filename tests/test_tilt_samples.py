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


def test_samples_carry_month_and_solar_hour():
    s = clear_sky_year(*NAJAF, day_step=15, minutes=60)
    assert {x.month for x in s} == set(range(1, 13))
    assert all(0.0 <= x.solar_hour < 24.0 for x in s)
    noonish = [x for x in s if x.month == 6 and 11.0 <= x.solar_hour <= 13.0]
    assert noonish and min(x.zenith for x in noonish) < 15.0


def test_morning_samples_have_a_small_solar_hour():
    s = clear_sky_year(*NAJAF, day_step=30, minutes=60)
    morning = [x for x in s if x.azimuth < 180.0]
    afternoon = [x for x in s if x.azimuth > 180.0]
    assert max(x.solar_hour for x in morning) <= 12.6
    assert min(x.solar_hour for x in afternoon) >= 11.4


def test_month_sampler_covers_every_month_with_calendar_weights():
    from solar_toolkit.tilt import clear_sky_months

    s = clear_sky_months(*NAJAF, minutes=60)
    assert {x.month for x in s} == set(range(1, 13))
    # with hourly steps every sample carries one hour times the days in its month (2026: not a leap year)
    days = {1: 31, 2: 28, 4: 30, 7: 31, 11: 30}
    for month, n in days.items():
        assert {x.hours for x in s if x.month == month} == {float(n)}


def test_month_sampler_total_daylight_matches_the_year_sampler():
    from solar_toolkit.tilt import clear_sky_months

    year = sum(x.hours for x in clear_sky_year(*NAJAF, day_step=5, minutes=60))
    months = sum(x.hours for x in clear_sky_months(*NAJAF, minutes=60))
    assert months == pytest.approx(year, rel=0.02)


def test_month_sampler_rejects_bad_resolution():
    from solar_toolkit.tilt import clear_sky_months

    with pytest.raises(ValueError):
        clear_sky_months(*NAJAF, minutes=0)
