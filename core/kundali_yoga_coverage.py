"""Machine-readable coverage declaration for currently supported Kundali yoga checks."""
SUPPORTED = {
    "Gaja-Kesari": "Jupiter in a sign kendra from Moon; strength and cancellation omitted.",
    "Budha-Aditya": "Sun-Mercury longitude proximity heuristic; combustion and dignity incomplete.",
    "Guru-Mangala": "Mars and Jupiter sharing a sign; additional conditions omitted.",
}
UNIMPLEMENTED = (
    "Pancha Mahapurusha and divisional strength checks",
    "Raja, Dhana and Viparita yoga catalogues",
    "Neecha-bhanga and cancellation conditions",
    "Combustion, retrogression, aspects and planetary strength integration",
)

def kundali_yoga_coverage():
    return {"supported": dict(SUPPORTED), "unimplemented": list(UNIMPLEMENTED),
            "complete_catalogue": False,
            "disclaimer": "A missing flag is not proof that no traditional yoga exists in the chart."}
