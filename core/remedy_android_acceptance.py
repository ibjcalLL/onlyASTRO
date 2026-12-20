"""Release acceptance matrix for Remedy dashboard Android verification."""
ANDROID_REMEDY_ACCEPTANCE = (
    ("Yantra catalogue", "Open all entries; verify text and diagram remain readable while scrolling."),
    ("Mantra catalogue", "Verify Sanskrit, Bengali and Roman text render without clipping or missing glyphs."),
    ("Classification table", "Verify all twelve cells remain reachable with horizontal and vertical scrolling."),
    ("Navigation", "Open and leave Remedy without losing the selected dashboard state."),
    ("Accessibility", "Verify readable contrast, touch targets and system font scaling."),
)

def remedy_android_acceptance_complete(results):
    if not isinstance(results, dict): return False
    return all(results.get(name) is True for name, _ in ANDROID_REMEDY_ACCEPTANCE)
