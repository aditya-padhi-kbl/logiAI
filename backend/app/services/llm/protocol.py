from typing import Protocol

from app.schemas.ai import AvailableShipmentContext, ShipmentExplanation


class LLMProvider(Protocol):
    async def generate_explanation(self, context: AvailableShipmentContext, prompt: str) -> ShipmentExplanation:...