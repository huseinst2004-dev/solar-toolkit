import pytest

from solar_toolkit.tilt import (
    annual_energy,
    clear_sky_year,
    facing_equator,
    optimal_orientation,
    optimal_tilt,
)

NAJAF = (31.9967, 44.3361)


@pytest.fixture(scope="module")
def najaf():
    return clear_sky_year(*NAJAF, day_step=15, minutes=60)


def test_optimal_tilt_for_najaf_is_a_bit_below_the_latitude(najaf):
    tilt, energy = optimal_tilt(najaf, 180.0)
    assert 22.0 <= tilt <= 34.0
    assert energy > annual_energy(najaf, 0.0, 180.0)


def test_optimum_beats_both_flat_and_vertical(najaf):
    tilt, energy = optimal_tilt(najaf, 180.0)
    assert energy > annual_energy(najaf, 0.0, 180.0)
    assert energy > annual_energy(najaf, 90.0, 180.0)


def test_south_facing_beats_north_facing_in_the_northern_hemisphere(najaf):
    assert annual_energy(najaf, 30.0, 180.0) > annual_energy(najaf, 30.0, 0.0)


def test_winter_optimum_is_steeper_than_summer(najaf):
    winter = optimal_tilt(najaf, 180.0, where=lambda s: s.day_of_year <= 60 or s.day_of_year >= 320)[0]
    summer = optimal_tilt(najaf, 180.0, where=lambda s: 120 <= s.day_of_year <= 240)[0]
    assert winter > summer + 25.0


def test_joint_search_prefers_a_roughly_south_facing_panel(najaf):
    o = optimal_orientation(najaf, NAJAF[0])
    assert 165.0 <= o.azimuth <= 195.0
    assert 22.0 <= o.tilt <= 34.0
    assert o.energy >= optimal_tilt(najaf, 180.0)[1] - 1e-6


def test_optimal_tilt_grows_with_latitude():
    tilts = []
    for lat in (5.0, 25.0, 45.0):
        s = clear_sky_year(lat, 20.0, day_step=20, minutes=60)
        tilts.append(optimal_tilt(s, facing_equator(lat))[0])
    assert tilts == sorted(tilts) and tilts[0] < tilts[-1] - 20.0


def test_southern_hemisphere_panels_face_north():
    assert facing_equator(-33.9) == 0.0
    s = clear_sky_year(-33.9, 18.4, day_step=20, minutes=60)
    assert annual_energy(s, 30.0, 0.0) > annual_energy(s, 30.0, 180.0)


def test_cli_reports_the_optimum(capsys):
    from solar_toolkit.tilt import main

    assert main(["31.9967", "44.3361"]) == 0
    out = capsys.readouterr().out
    assert "best fixed orientation  tilt 29 deg, azimuth 180 deg" in out
    assert "winter / summer optimum" in out
