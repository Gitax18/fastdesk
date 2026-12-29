import pytest
from pydantic import ValidationError

from app.schemas.triage import TicketTriage

VALID = {
    "department": "it",
    "category": "vpn_network",
    "priority": "medium",
    "confidence": 0.9,
    "reasoning_summary": "VPN issue",
}


@pytest.mark.parametrize(
    "change", [{"department": "legal"}, {"priority": "urgent"}, {"confidence": 1.5}]
)
def test_invalid_triage_is_rejected(change):
    assert TicketTriage(**VALID)
    with pytest.raises(ValidationError):
        TicketTriage(**VALID | change)
