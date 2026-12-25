from solar_toolkit.__main__ import main


def test_cli_prints_daylight_report(capsys):
    assert main(["31.9967", "44.3361", "2026-12-25", "--utc-offset", "3"]) == 0
    out = capsys.readouterr().out
    assert "sunrise" in out and "sunset" in out
    assert "day length  10." in out
