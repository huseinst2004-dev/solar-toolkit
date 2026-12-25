import pytest

from solar_toolkit.climate import IRAQ_CENTRAL
from solar_toolkit.inverter import clipping_loss, dc_ac_ratio, inverter_size_for
from solar_toolkit.tilt import clear_sky_months

NAJAF = (31.9967, 44.3361)


@pytest.fixture(scope="module")
def months():
    return clear_sky_months(*NAJAF, minutes=30)


def test_ratio_and_size_are_inverses():
    assert dc_ac_ratio(6.0, 5.0) == pytest.approx(1.2)
    assert inverter_size_for(6.0, 1.2) == pytest.approx(5.0)
    assert dc_ac_ratio(6.0, inverter_size_for(6.0, 1.3)) == pytest.approx(1.3)


def test_bad_powers_rejected():
    with pytest.raises(ValueError):
        dc_ac_ratio(0.0, 5.0)
    with pytest.raises(ValueError):
        inverter_size_for(5.0, 0.0)


def test_clipping_grows_with_the_ratio(months):
    losses = [clipping_loss(months, 29.0, 180.0, 6.0, 6.0 / r, IRAQ_CENTRAL).loss_fraction for r in (1.0, 1.2, 1.5, 2.0)]
    assert losses == sorted(losses)
    assert losses[0] < 0.01
    assert losses[-1] > 0.05


def test_a_ratio_of_1_2_loses_little_in_clear_sky(months):
    assert clipping_loss(months, 29.0, 180.0, 6.0, 5.0, IRAQ_CENTRAL).loss_fraction < 0.03


def test_energy_accounting_is_consistent(months):
    r = clipping_loss(months, 29.0, 180.0, 6.0, 3.0, IRAQ_CENTRAL)
    assert r.clipped_kwh == pytest.approx(r.loss_fraction * r.dc_kwh)
    assert 0 < r.clipped_kwh < r.dc_kwh


def test_invalid_efficiency_rejected(months):
    with pytest.raises(ValueError):
        clipping_loss(months, 29.0, 180.0, 6.0, 5.0, IRAQ_CENTRAL, inverter_efficiency=1.5)
