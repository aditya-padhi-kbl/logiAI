from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.ai import (
    ShipmentExplanation,
    UnavailableShipmentContext,
)
from app.services.llm.protocol import LLMProvider
from app.services.shipments import NotFoundError
from app.services.shipmentInvestigationService import ShipmentInvestigationService


class ShipmentExplanationService:
    def __init__(
        self,
        llm: LLMProvider,
        shipment_investigation_service: ShipmentInvestigationService,
    ) -> None:
        self.llm = llm
        self.shipment_investigation_service = shipment_investigation_service

    async def explain(
        self, session: AsyncSession, shipment_id: UUID, prompt: str
    ) -> ShipmentExplanation:
        context = await self.shipment_investigation_service.investigate(
            session, shipment_id
        )
        if isinstance(context, UnavailableShipmentContext):
            raise NotFoundError("Shipment not found")

        return await self.llm.generate_explanation(context, prompt)
