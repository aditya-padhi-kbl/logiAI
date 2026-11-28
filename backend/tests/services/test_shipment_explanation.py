from typing import NoReturn, cast
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.ai.ai_routes import create_shipment_explanation
from app.schemas.ai import (
    AvailableShipmentContext,
    ExplainShipmentRequest,
    ShipmentExplanation,
    UnavailableShipmentContext,
)
from app.services.shipmentExplanationService import ShipmentExplanationService
from app.services.shipmentInvestigationService import ShipmentInvestigationService
from app.services.shipments import NotFoundError


class MissingShipmentInvestigator(ShipmentInvestigationService):
    async def investigate(
        self, session: AsyncSession, shipment_id: UUID
    ) -> AvailableShipmentContext | UnavailableShipmentContext:
        return UnavailableShipmentContext(available=False)


class UnusedLLM:
    async def generate_explanation(
        self, context: AvailableShipmentContext, prompt: str
    ) -> NoReturn:
        raise AssertionError("LLM should not be called for a missing shipment")


@pytest.mark.asyncio
async def test_explain_raises_not_found_for_missing_shipment() -> None:
    service = ShipmentExplanationService(
        UnusedLLM(),
        MissingShipmentInvestigator(),
    )

    with pytest.raises(NotFoundError, match="Shipment not found"):
        await service.explain(
            cast(AsyncSession, None), uuid4(), "Explain this shipment"
        )


class MissingExplanationService:
    async def explain(
        self, session: AsyncSession, shipment_id: UUID, prompt: str
    ) -> ShipmentExplanation:
        raise NotFoundError("Shipment not found")


@pytest.mark.asyncio
async def test_explanation_route_returns_404_for_missing_shipment() -> None:
    with pytest.raises(HTTPException) as error:
        await create_shipment_explanation(
            uuid4(),
            ExplainShipmentRequest(prompt="Explain this shipment"),
            cast(AsyncSession, None),
            cast(ShipmentExplanationService, MissingExplanationService()),
        )

    assert error.value.status_code == 404
    assert error.value.detail == "Shipment not found"
