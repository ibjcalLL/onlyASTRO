from pathlib import Path


def _home_source():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    return source.split('home=Screen(name="home")', 1)[1].split('report_screen=Screen(name="report")', 1)[0]


def test_home_shortcuts_cover_each_approved_workspace():
    home = _home_source()
    for label, target in (("Reports", "report"), ("Kundali", "kundali"), ("Horoscope Matching", "matching"), ("Yantra and Mantra", "remedy"), ("Settings", "settings")):
        assert f'("{label}", "{target}"' in home


def test_shortcuts_use_shared_screen_switcher():
    assert "self._switch_screen(screen)" in _home_source()
