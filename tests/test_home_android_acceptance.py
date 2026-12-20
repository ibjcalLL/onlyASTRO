from pathlib import Path


def test_home_scroll_and_controls_have_explicit_android_sized_heights():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    home = source.split('home=Screen(name="home")', 1)[1].split('report_screen=Screen(name="report")', 1)[0]
    assert "home_scroll=ScrollView" in home
    assert "height=dp(48)" in home
    assert "home_scroll.add_widget(home_content)" in home


def test_home_shortcuts_only_navigate_and_do_not_start_calculation():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    home = source.split('home=Screen(name="home")', 1)[1].split('report_screen=Screen(name="report")', 1)[0]
    assert "self._switch_screen(screen)" in home
    assert "self.generate(" not in home
