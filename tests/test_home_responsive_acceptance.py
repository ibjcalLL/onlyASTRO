from pathlib import Path


def test_home_form_switches_column_count_for_compact_screens():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "compact_layout = Window.width < dp(520)" in source
    assert "GridLayout(cols=1 if compact_layout else 2" in source


def test_home_content_is_scrollable_and_workspace_grid_is_bounded_to_two_columns():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "home_scroll=ScrollView(do_scroll_x=False" in source
    assert "workspace_grid = GridLayout(" in source
    assert "cols=2" in source
