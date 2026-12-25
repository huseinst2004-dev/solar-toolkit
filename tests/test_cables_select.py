import pytest

from solar_toolkit.cables import STANDARD_SECTIONS, select_cross_section

# Deliberately made-up capacities for testing the selection logic only.
FAKE_AMPACITY = {1.5: 10.0, 2.5: 14.0, 4.0: 19.0, 6.0: 25.0, 10.0: 34.0, 16.0: 45.0, 25.0: 60.0, 35.0: 75.0}


def test_longer_runs_need_bigger_cables():
    short = select_cross_section(10.0, 20.0, 600.0, 1.0).cross_section_mm2
    long_ = select_cross_section(10.0, 200.0, 600.0, 1.0).cross_section_mm2
    assert long_ > short


def test_result_respects_the_limit_and_is_the_smallest_that_does():
    sel = select_cross_section(12.0, 80.0, 600.0, 1.0)
    assert sel.drop.drop_percent <= 1.0
    smaller = [s for s in STANDARD_SECTIONS if s < sel.cross_section_mm2]
    if smaller:
        from solar_toolkit.cables import dc_drop

        assert dc_drop(12.0, 80.0, smaller[-1], 600.0).drop_percent > 1.0


def test_ampacity_can_force_a_larger_section_than_the_drop_requires():
    free = select_cross_section(30.0, 5.0, 600.0, 5.0)
    limited = select_cross_section(30.0, 5.0, 600.0, 5.0, ampacity=FAKE_AMPACITY)
    # 30 A over 5 m barely drops any voltage, so the drop alone would accept the smallest cable
    assert free.cross_section_mm2 == 1.5
    assert limited.cross_section_mm2 == 10.0  # first section rated for 30 A in the table
    assert limited.limited_by == "ampacity" and limited.ampacity_checked


def test_without_a_table_the_ampacity_is_flagged_as_unchecked():
    assert select_cross_section(10.0, 30.0, 600.0, 1.0).ampacity_checked is False


def test_derating_pushes_the_choice_up():
    base = select_cross_section(20.0, 10.0, 600.0, 3.0, ampacity=FAKE_AMPACITY).cross_section_mm2
    hot = select_cross_section(20.0, 10.0, 600.0, 3.0, ampacity=FAKE_AMPACITY, derating=0.6).cross_section_mm2
    assert hot > base


def test_ac_selection_works_and_passes_options_through():
    sel = select_cross_section(32.0, 60.0, 400.0, 2.0, kind="ac", phases=3, power_factor=0.95)
    assert sel.drop.drop_percent <= 2.0


def test_impossible_requests_raise():
    with pytest.raises(ValueError):
        select_cross_section(200.0, 5000.0, 230.0, 0.1)


def test_bad_arguments_raise():
    with pytest.raises(ValueError):
        select_cross_section(10.0, 10.0, 600.0, 1.0, kind="dc-ac")
    with pytest.raises(ValueError):
        select_cross_section(10.0, 10.0, 600.0, 0.0)


def test_cli_prints_the_section_and_the_ampacity_warning(capsys):
    from solar_toolkit.cables import main

    assert main(["--current", "10", "--length", "30", "--voltage", "600", "--max-drop", "1"]) == 0
    out = capsys.readouterr().out
    assert "section" in out and "mm2" in out
    assert "NOT checked" in out
