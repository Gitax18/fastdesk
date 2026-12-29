import logging

from app.schemas.triage import TicketTriage, TriageSource
from app.triage import fallback, jev

logger = logging.getLogger(__name__)


def classify(title: str, description: str) -> tuple[TicketTriage, TriageSource]:
    """Try Jev first. Any failure falls back to keywords, so triage always returns a result."""
    try:
        return jev.to_triage(jev.decide(title, description)), "jev"
    except Exception as exc:  # noqa: BLE001 - triage must never fail the request
        logger.warning("Jev triage failed (%s), using keyword fallback", type(exc).__name__)
        return fallback.classify(title, description), "fallback"
