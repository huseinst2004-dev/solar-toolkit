import pytest

from solar_toolkit.climate import IRAQ_CENTRAL
from solar_toolkit.tilt import annual_energy, clear_sky_months
from solar_toolkit.yield_model import monthly_energy

NAJAF = (31.9967, 44.3361)


@pytest.fixture(scope="module")
def months():
    return clear_sky_months(*NAJAF, minutes=60)


@pytest.fixture(scope="module")
def result(months):
    return monthly_energy(months, 29.0, 180.0, 5.0, IRAQ_CENTRAL)


def test_twelve_months_in_order(result):
    assert [r.month for r in result] == list(range(1, 13))


def test_plane_of_array_energy_matches_the_annual_integral(months, result):
    assert sum(r.poa_kwh_m2 for r in result) == pytest.approx(annual_energy(months, 29.0, 180.0), rel=1e-9)


def test_cells_run_much_hotter_in_summer(result):
    jan, jul = result[0], result[6]
    assert jul.mean_cell_temp > jan.mean_cell_temp + 18.0
    assert 50.0 < jul.mean_cell_temp < 75.0


def test_performance_ratio_drops_in_the_heat(result):
    assert result[6].performance_ratio < result[0].performance_ratio - 0.05
    assert all(0.6 < r.performance_ratio < 0.9 for r in result)


def test_a_bigger_array_makes_proportionally_more_energy(months):
    a = sum(r.ac_kwh for r in monthly_energy(months, 29.0, 180.0, 5.0, IRAQ_CENTRAL))
    b = sum(r.ac_kwh for r in monthly_energy(months, 29.0, 180.0, 10.0, IRAQ_CENTRAL))
    assert b == pytest.approx(2 * a)


def test_yearly_specific_yield_is_realistic_for_clear_sky_in_iraq(result):
    kwh_per_kwp = sum(r.ac_kwh for r in result) / 5.0
    assert 1700 < kwh_per_kwp < 2200


def test_hot_climate_costs_energy_compared_with_a_mild_one(months):
    from solar_toolkit.climate import Climate

    mild = Climate((15.0,) * 12, (10.0,) * 12)
    hot = sum(r.ac_kwh for r in monthly_energy(months, 29.0, 180.0, 5.0, IRAQ_CENTRAL))
    cool = sum(r.ac_kwh for r in monthly_energy(months, 29.0, 180.0, 5.0, mild))
    assert cool > hot * 1.04


def test_invalid_efficiency_rejected(months):
    with pytest.raises(ValueError):
        monthly_energy(months, 29.0, 180.0, 5.0, IRAQ_CENTRAL, system_efficiency=0.0)


def test_cli_prints_a_twelve_month_table(capsys):
    from solar_toolkit.yield_model import main

    assert main(["31.9967", "44.3361", "--kwp", "5"]) == 0
    out = capsys.readouterr().out
    assert "tilt 29 deg, azimuth 180 deg" in out
    assert all(m in out for m in ("Jan", "Jun", "Dec"))
    assert "specific yield" in out
