from core.report_export import plain_report


def test_plain_report_removes_kivy_markup_and_normalizes_text():
    result = plain_report("[b]JyotiSangam[/b] &bl;বাংলা&br;")
    assert result == "JyotiSangam [বাংলা]"
