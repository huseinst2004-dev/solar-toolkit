import pytest

from solar_toolkit.geometry import angle_of_incidence, cos_angle_of_incidence, panel_normal, sun_vector


def test_flat_panel_normal_points_up():
    assert panel_normal(0, 123) == pytest.approx((0.0, 0.0, 1.0), abs=1e-12)


def test_south_facing_vertical_panel_normal_points_south():
    e, n, u = panel_normal(90, 180)
    assert (e, n, u) == pytest.approx((0.0, -1.0, 0.0), abs=1e-12)


def test_sun_overhead_is_normal_to_flat_panel():
    assert angle_of_incidence(0, 180, 0, 0) == pytest.approx(0.0, abs=1e-4)


def test_sun_overhead_on_vertical_panel_is_grazing():
    assert angle_of_incidence(90, 180, 0, 0) == pytest.approx(90.0, abs=1e-9)


def test_panel_tilted_towards_the_sun_is_perpendicular():
    # sun due south at 40 degrees from the zenith; panel tilted 40 degrees facing south
    # acos is ill-conditioned near 1, so allow a few millionths of a degree
    assert angle_of_incidence(40, 180, 40, 180) == pytest.approx(0.0, abs=1e-4)


def test_sun_behind_panel_gives_negative_cosine():
    # low sun in the north, panel facing south: the rays hit the back of the panel
    assert cos_angle_of_incidence(30, 180, 80, 0) < 0


def test_sun_vector_is_unit_length():
    x, y, z = sun_vector(37, 211)
    assert x * x + y * y + z * z == pytest.approx(1.0)


def test_invalid_tilt_rejected():
    with pytest.raises(ValueError):
        panel_normal(-5, 180)
