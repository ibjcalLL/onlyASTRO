"""Transactional ordering for the local report-history preference."""

from core.report_history_store import clear_history


def apply_history_preference(config, history_path, enabled, clear_fn=clear_history):
    """Clear persisted history before committing an opt-out preference.

    If clearing fails, the existing preference remains unchanged. Enabling
    history simply persists the preference; existing records are not recreated.
    """
    if not hasattr(config, "set") or not hasattr(config, "write"):
        raise TypeError("A writable application config is required.")
    enabled = bool(enabled)
    if not enabled:
        clear_fn(history_path)
    config.set("preferences", "save_report_history", "true" if enabled else "false")
    config.write()
    return enabled
