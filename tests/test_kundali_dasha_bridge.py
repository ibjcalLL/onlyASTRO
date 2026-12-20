from datetime import datetime, timezone
import pytest
from core.kundali_dasha_bridge import kundali_dasha_timeline

def test_bridge_returns_dated_maha_and_antar_periods():
    chart = {"positions": {"Moon": 45.0}}
    result = kundali_dasha_timeline(chart, datetime(1990,1,2,tzinfo=timezone.utc), mahadasha_count=2)
    assert len(result["mahadashas"]) == 2
    assert len(result["mahadashas"][0]["antardashas"]) == 9
    assert result["birth_balance_years"] > 0

def test_bridge_rejects_missing_moon():
    with pytest.raises(ValueError, match="Moon"):
        kundali_dasha_timeline({}, datetime(1990,1,2,tzinfo=timezone.utc))
