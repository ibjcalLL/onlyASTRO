"""Metadata and epoch-sequence audit for independent ephemeris fixtures."""
from math import isfinite


def validate_ephemeris_epoch_set(epochs, *, time_scale, centre, coordinate_kind):
    """Validate ordered Julian-day epochs and explicit coordinate conventions."""
    if time_scale not in ("TT", "TDB", "UT1", "UTC"):
        raise ValueError("Unsupported or missing time scale.")
    if not isinstance(centre, str) or not centre.strip():
        raise ValueError("A named coordinate centre is required.")
    if coordinate_kind not in ("apparent_geocentric", "geometric_geocentric", "topocentric"):
        raise ValueError("coordinate_kind must explicitly identify the coordinate convention.")
    if not isinstance(epochs, (list, tuple)) or not epochs:
        raise ValueError("At least one Julian-day epoch is required.")
    checked = []
    previous = None
    for index, epoch in enumerate(epochs):
        if isinstance(epoch, bool) or not isinstance(epoch, (int, float)):
            raise TypeError(f"Epoch {index} must be numeric Julian day.")
        epoch = float(epoch)
        if not isfinite(epoch):
            raise ValueError(f"Epoch {index} must be finite.")
        if previous is not None and epoch <= previous:
            raise ValueError("Epochs must be strictly increasing without duplicates.")
        checked.append(epoch)
        previous = epoch
    return {
        "epochs": checked,
        "epoch_count": len(checked),
        "time_scale": time_scale,
        "centre": centre.strip(),
        "coordinate_kind": coordinate_kind,
        "validated": True,
    }
