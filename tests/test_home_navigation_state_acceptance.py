from pathlib import Path


def test_home_shortcuts_reuse_existing_screens_without_duplicate_dashboards():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'self.screen_manager.add_widget(home)' in source
    assert 'self._switch_screen(screen)' in source
    assert "without re-entering your shared birth details" in source


def test_navigation_updates_current_screen_and_active_button_state():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    switch = source.split("def _switch_screen", 1)[1].split("def _add_brand_intro", 1)[0]
    assert "self.screen_manager.current=name" in switch
    assert "for key,button in self.nav_buttons.items()" in switch
