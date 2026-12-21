from core.report_history_preferences import apply_history_preference


class FakeConfig:
    def __init__(self):
        self.values = {}
        self.writes = 0

    def set(self, section, key, value):
        self.values[(section, key)] = value

    def write(self):
        self.writes += 1


def test_opt_out_clears_history_before_persisting_disabled_preference():
    config = FakeConfig()
    events = []

    def clear(path):
        events.append(("clear", path))

    result = apply_history_preference(config, "/private/history.json", False, clear)
    assert result is False
    assert events == [("clear", "/private/history.json")]
    assert config.values[("preferences", "save_report_history")] == "false"
    assert config.writes == 1


def test_opt_out_clear_failure_does_not_persist_disabled_preference():
    config = FakeConfig()

    def fail(_path):
        raise OSError("storage unavailable")

    try:
        apply_history_preference(config, "/private/history.json", False, fail)
    except OSError:
        pass
    else:
        raise AssertionError("Expected clear failure to propagate")
    assert ("preferences", "save_report_history") not in config.values
    assert config.writes == 0


def test_opt_in_persists_without_clearing_existing_history():
    config = FakeConfig()
    calls = []
    result = apply_history_preference(config, "/private/history.json", True,
                                      lambda path: calls.append(path))
    assert result is True
    assert calls == []
    assert config.values[("preferences", "save_report_history")] == "true"
    assert config.writes == 1
